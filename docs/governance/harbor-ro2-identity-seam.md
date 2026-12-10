<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# RP-2 specification — one identity seam for every reader

> Named `RO-2` until 2026-11-03; `RP-2` replaces it in live text and `RO-2` stays its alias (contract § Rulings of 2026-11-03). The dated rulings below keep the name they were written with.


**2026-10-18. Status: tranche 1 landed (2026-10-19, the seam, its witness and a seeded baseline of 187 rows); tranche 2 landed (2026-10-19, the 21 REQ and TASK rows retired, 166 remain); tranche 3 landed (2026-10-19, the 37 OBPI rows retired, 126 remain, and the separator-less brief finders closed); tranche 4 landed (2026-10-19, the 39 ADR rows retired, 87 remain); tranche 5 landed (2026-10-19, the 19 `parent` and 68 `compose` rows retired, 0 remain); RO-2 closed 2026-10-19.** Operator: **g0**. Repair order RO-2 of the
[harbor pilotage drydock](harbor-pilotage-candidate-2026-10-15.md#repair-orders), mandate item 2:
give REQ, TASK and release identity independent of the ADR, by alias and resolver, renaming nothing
before 1.0. This is phase 1 of [`ADR-pool.identifier-ladder-migration`](../design/adr/pool/ADR-pool.identifier-ladder-migration.md),
pulled forward by R5. It changes no identifier, and the 1.0 rename (that ADR's phase 2) is not part of it.

## Rulings

Operator selections of 2026-10-18, each recorded as an insight (scope `drydock-ro2`):

- **Shape:** *"One RO, tranches (Rec.)"*. RO-2 stays one order, cut into the five tranches below.
  Each tranche is one act. Tranches 2 to 5 may land in parallel on cheaper sessions once tranche 1
  is in.
- **Witness:** *"Ratchet to zero (Rec.)"*. A validator finds every id-grammar pattern and
  spelling-derived parent outside the seam. Today's sites seed a baseline that may only shrink and
  takes no additions. RO-2 closes when the baseline is empty.

## The population, measured 2026-10-18

RO-2's row said nine grammar copies. That figure has no recorded measurement and understates the
population roughly tenfold.

| Measure | Value |
|---|---|
| Python files under `src/gzkit` naming `ADR-` or `OBPI-` | 371 (command 1) |
| Test files with `@covers` REQ bindings | 358 (command 2) |
| Scenario REQ tags | 415, 343 distinct (command 3) |
| Single-line compiled id patterns | 83 (command 4) |
| Independent grammar copies, multi-line and inline included | about 118 (REQ 23, TASK 10, OBPI about 42, ADR about 55), plus 7 in JSON schemas; read by hand |
| Sites deriving a parent from an id's spelling | 28 (OBPI→ADR 6, REQ→OBPI/ADR 10, TASK→REQ/OBPI/ADR 12), plus about 9 reverse ADR→children prefix scans; read by hand |
| Resolver paths | about 14; read by hand |

```bash
grep -rlE 'ADR-|OBPI-' src/gzkit --include='*.py' | wc -l                       # 1
grep -rlE '@covers\(.REQ-|covers\("REQ-' tests | wc -l                          # 2
grep -rhoE '@REQ-[0-9.]+-[0-9]+-[0-9]+' features | wc -l                         # 3
grep -rnE 're\.compile\(|pattern=' src/gzkit | grep -E 'ADR-|OBPI-|REQ-|TASK-' | grep -c '\.py:'   # 4
```

Tranche 1's validator replaces the hand counts with its own baseline. The hand figures are
illustrative, and the baseline file is the authority.

**What exists to build on.**

- `Ledger.canonicalize_id` (`src/gzkit/ledger.py`) folds `artifact_renamed` events through
  `obpi_lifecycle.fold_renames`. It has 56 call sites.
- `artifact_prefix.active_prefix_matches` (GHI #1162) expands a short id and drops parked or
  withdrawn keys when an active one remains. The handoff citation checker and
  `common.resolve_obpi` use it.
- A canonical grammar body exists only for REQ (`triangle.REQ_ID_BODY`, strict, GHI #615) and for
  numeric TASK (`tasks.TaskId`, loose). OBPI and ADR have none, and the slug TASK form is spelled
  only inside `tasks._ANY_TASK_TRAILER_RE`.
- `core/models.py` carries an identity layer (`AdrId`, `ObpiId`, `ReqId`, `TaskId`,
  `IDENTITY_MODELS`) from ADR-0.0.10 (OBPI-0.0.10-02). It is attested and imported by no source
  module. Its `ReqId` is loose where `triangle.ReqId` is strict.

**Defects the inventory surfaced** (recorded as insights; direct fixes under `AGENTS.md` § Defect-fix
routing, independent of the tranches):

- `obpi_audit_cmd._derive_adr_id` used `rsplit("-", 1)`, so `OBPI-0.28.0-01-context-core` gave
  `ADR-0.28.0-01-context`. Fixed in `d111c1259` (2026-10-18): it reads the semver through
  `lock_manager.adr_id_from_obpi`, a site the baseline now holds.
- `commands/task.py:146` resolved a short OBPI id without `project_root`, so a phantom sibling kept
  it in short form (the GHI #653 divergence). Closed at tranche 3: `_resolve_obpi_id` follows the
  seam's `resolve_full`, and `_resolve_task_context` hands it the project root. The parked flag was
  already honoured through `active_prefix_matches`.
- `pipeline_markers.find_obpi_brief` and `obpi_precomplete.resolve_brief_path` glob `{id}*.md` with
  no `-` separator and take the first match, so `OBPI-0.28.0-1` matches items -10 to -19. Closed at
  tranche 3: both go through `pipeline_markers.select_obpi_brief`, which takes a stem equal to the id,
  else expands only across a `-`, and names no brief when the id stays ambiguous.

## The seam

**Home.** The identity layer in `src/gzkit/core/models.py`, extended rather than replaced
(`hexagonal-architecture.md` rule 8, *prefer subsumption to a parallel model*). ADR-0.0.10's attested
REQs over it are repaired at the surface, never deleted (`docs/governance/attested-req-subject-retirement.md`).
A resolver that reads the ledger lives beside it in the core and takes the ledger and the project
root as parameters (rule 4).

**It provides three things, and nothing outside it spells an id grammar or derives a parent:**

1. **One grammar body per kind**, exported as pattern text and as typed parsers:
   - ADR: the full form `ADR-<semver>-<slug>`, the short form `ADR-<semver>`, the pool form
     `ADR-pool.<slug>`, and the foundation test (`0.0.x`).
   - OBPI: the full form `OBPI-<semver>-<NN>-<slug>` and the short form `OBPI-<semver>-<NN>`.
   - REQ: `REQ-<semver>-<NN>-<MM>`.
   - TASK: the numeric form `TASK-<semver>-<NN>-<MM>-<PP>` and the slug form `TASK-<kebab>[-#<ghi>]`.

   Widths are settled once, in the seam. The strict `\d{2}` that both JSON schemas and
   `triangle` already pin is the starting point. A width change that would reject a live id
   (ledger, briefs, `@covers`, tags) is a finding put to the operator, never applied silently.
   `triangle.REQ_ID_BODY` and `tasks.TaskId` re-export from the seam, so existing imports keep
   working. The two JSON schemas take their patterns from the seam, by generation or by a test
   asserting byte equality.

   *Settled at tranche 1 (2026-10-19).* Every body pins two digits for an OBPI item, a REQ
   criterion and each TASK component, which tightened the TASK parser and the identity surfaces
   from `\d+`. Measured before the change, no live id in the ledger, the briefs, the commit
   trailers, the `@covers` bindings or the scenario tags uses another width; the odd widths that
   appear are captured test output and fixtures. The resolver takes no width into its match, so
   attested REQ-0.35.0-15-02 (an item's short form is the whole item number, whatever its width)
   stays true of it. `obpi.json`, `obpi_brief_structure.json` and `adr.json` carry the seam's
   patterns byte for byte (`tests/test_id_seam_grammar.py`).
2. **One resolver**, `resolve(id) -> Resolution`, built on the rename fold and
   `active_prefix_matches`:
   - It returns the canonical id, its kind, and whether it is active, parked or withdrawn.
   - A short id expands only across a `-` separator.
   - An id that stays ambiguous among active keys fails closed with every candidate named. It never
     takes a first match.
   - A reused numeric prefix is told apart by slug, by `artifact_renamed`, and by parked or
     withdrawn state. The fixture is `OBPI-0.28.0-01`: parked `chores-cli` under
     `ADR-pool.chores-system-maturity-absorption`, live `context-core` under
     `ADR-0.28.0-focused-context-loader`.
3. **One parent lookup**, `parent_of(id)`, that reads stored fields:
   - an OBPI's `parent` from its `obpi_created` event or brief frontmatter;
   - a TASK's `obpi_id` and REQ from its `task_started` event;
   - a REQ's containing brief from the brief index.

   Deriving a parent from an id's spelling survives only inside the seam, as the fallback for an
   artifact with no stored field. It is marked and counted, and it shrinks as RO-3's `member_of`
   lands. Every link it makes carries `source="spelling"`. A REQ no brief lists still resolves
   when its spelled OBPI is parked or withdrawn (pool demotion removes the brief and parks the
   OBPI), recorded as such; a REQ its live OBPI's brief does not list names nothing.

## The witness

Tranche 1 lands `gz validate --id-seam`, one scope in the default `gz check`:

- **The scan.** AST over `src/gzkit/**/*.py`:
  - every string literal handed to `re.compile`, `re.match`, `re.search`, `re.fullmatch`,
    `re.findall` or `re.sub`, or to a `pattern=` keyword, that encodes an `ADR-`, `OBPI-`, `REQ-` or
    `TASK-` grammar;
  - every slice, `split` or `rsplit` on a value the scan can tie to an id, and every prefix
    rewrite (`replace`, `removeprefix`) of an id prefix (kind `parent`);
  - every id-shaped f-string (a kind prefix first, no whitespace) that composes an id from parts:
    a parent recovered from parsed fields, a child-prefix scan, an input normalized to an id
    (kind `compose`). Without it the close condition could not see the spelling-derived parents
    and reverse prefix scans tranche 5 retires.

  Code inside the seam module is exempt. Embedded hook scripts (`src/gzkit/hooks/scripts/`) are
  scanned as the strings they are, or listed in the baseline as one row each.
- **The baseline.** `data/id_seam_baseline.json` lists today's sites keyed by file and enclosing
  symbol, never by line number, so an unrelated edit does not churn it. It is registered in
  `data/waiver_ratchet_registry.json` as a `shrink-ratchet` with its `baseline_count`. A site that is
  not in the baseline fails the scope. A row whose site is gone must be deleted, so the baseline
  cannot carry dead rows.
- **The resolution check.** Every `@covers` REQ, every scenario REQ tag, and every OBPI and ADR id
  in brief frontmatter resolves through `resolve` to exactly one active canonical id, or to a parked
  or withdrawn one recorded as such. A `@covers` binds on a module- or class-level definition; one
  on a function nested in a test body is that test's fixture (`covers()`'s own negative tests).
- **Close condition.** The baseline is empty; the resolution check passes; `gz check` passes.
  *Amended 2026-12-10* (operator, verbatim *"a"*; the contract's § Rulings of 2026-12-10): the
  baseline holds no row but the `spelling` rows of the seam's marked fallback, which the ruling of
  2026-12-08 keeps and which only shrink.

## Tranches

Each tranche is one act under § Records of the contract: one commit with a `Task:` trailer
(`TASK-ro2-<slug>`), a failing test observed first, `gz arb red --commit` with its verdict, a
passage-log row with before and after counts read from the baseline, and every reader it touches
moved in the same commit.

| # | Scope | Done when |
|---|---|---|
| 1 | The seam (grammar bodies, `resolve`, `parent_of`), the JSON schemas tied to it, `gz validate --id-seam` with its baseline and registry entry, and the resolution check | The baseline is seeded and committed. The resolution check passes. The `OBPI-0.28.0-01` fixture resolves both ways, and an ambiguous short id fails closed. |
| 2 | REQ and TASK readers: the 23 REQ and 10 TASK copies, and the slug TASK form | No REQ or TASK row remains in the baseline. *Landed 2026-10-19:* every reader embeds `REQ_ID_BODY`, `REQ_ID_BODY_PLAIN`, `TASK_ID_BODY`, `TASK_ID_BODY_PLAIN` or `TASK_SLUG_ID_BODY`; the commit-message reader in `mx/log.py` cites the item-criterion form (`REQ-NN-MM`), so the seam gained `REQ_SHORT_ID_BODY` for it. |
| 3 | OBPI readers and brief finders, the separator-less globs included | No OBPI row remains. *Landed 2026-10-19:* every reader embeds `OBPI_SHORT_ID_BODY`, `OBPI_ID_PARTS_BODY`, `OBPI_FRONTMATTER_ID_PATTERN` or `OBPI_ID_BODY`. Three tolerant readers keep their breadth as seam bodies of their own: `ARTIFACT_REF_BODY` (the brief cross-reference audit reads a malformed item as drift), `OBPI_ANY_WIDTH_SHORT_ID_BODY` (attested REQ-0.35.0-15-02, the whole item number whatever its width) and `ARTIFACT_PREFIX_BODY` (a parent link may name any PRD, ADR or OBPI). The hook generators substitute the seam bodies into their scripts at render time. |
| 4 | ADR readers and package finders | No ADR row remains |
| 5 | The 28 parent-recovery sites and the reverse prefix scans, through `parent_of`: the `parent` and `compose` rows | No spelling-derived parent remains outside the seam. The baseline is empty, and RO-2 closes. *Landed 2026-10-19:* the seam gained pure composition helpers (`compose_adr_id`, `compose_obpi_id`, `compose_req_id`, `compose_task_id`, the pool and full ADR forms), child-prefix helpers (`adr_prefix`, `obpi_prefix`, `req_prefix`, `task_prefix`), input normalizers (`normalize_adr_input`, `normalize_obpi_input`, `normalize_pool_adr_input`) and `spelled_parent` with its hops, the marked fallback `parent_of` now calls. A reader that holds no ledger calls the pure helper; `triangle.ReqId` and `tasks.TaskId` carry `obpi_id`, `adr_id`, `req_id` and `task_prefix` properties over them. The two embedded hook scripts stopped spelling an id: the completion validator substitutes `ADR_ID_TEMPLATE`, and the staleness hook matches a brief stem equal to the id or extended across a `-`. |

**Boundaries.** RO-2 renames nothing, writes no `artifact_renamed` event, changes no grammar a live id
depends on without an operator ruling, and authors no catalog entry (that is RO-3). `tests/` and
`features/` are read by the resolution check but are not scanned for copies. A copy found there is a
finding for the tranche that owns its kind.

**Known uncertainties, read at tranche 1 before the baseline was seeded (2026-10-19).**

- `obpi_precomplete.resolve_obpi_at_entry` adds no resolution logic. It loads the config, builds
  the ledger, calls `resolve_obpi_file` and translates its two errors into `ObpiEntryError`.
  Tranche 3 moves `resolve_obpi` under it, and the wrapper follows unchanged.
- The embedded hook scripts are the source of the shipped hooks, not copies of them. `gz agent
  sync` renders each generator in `src/gzkit/hooks/scripts/` to `.claude/hooks/`, through ruff
  format; all fifteen rendered files equal the formatted generator output. The scan reads
  `src/gzkit` only, so each grammar is counted once, at its generator.
- Tests and features parse ids by regex at five sites, all assertions or test filters
  (`tests/governance/test_kind_invariance_docs.py` twice, three `assertRegex` calls). None feeds a
  reader, so none is a tranche's row.

**Seeded baseline (2026-10-19).** 187 rows, 221 sites: ADR 47 sites in 41 rows, OBPI 40 in 37,
REQ 20 in 16, TASK 7 in 5, `parent` 22 in 19, `compose` 85 in 69. The hand counts above
(about 118 grammar copies) agree with the scan's 114 grammar sites; `compose` is the population
the hand count did not measure.

## Before-figures

The requirements-model baselines of 2026-10-18 (passage log) stand as RO-2's before-figures for the
trace key: 361 of 736 test files carry `@covers`; 731 REQs have no test; 1,340 of 19,241 ledger
events name a REQ. They are re-read when RO-2 closes.

**After-figures (2026-10-19, read when RO-2 closed).** `data/id_seam_baseline.json` holds 0 rows and `baseline_count` is 0. Ledger events naming a REQ: 1,340 of 19,333 (`grep -c 'REQ-' .gzkit/ledger.jsonl`), the same 1,340 as before, since RO-2 writes no event. Test files carrying `@covers`: 360 of 752 `test_*.py` files by `grep -rlE '@covers\(.REQ-|covers\("REQ-' tests`; the before-figures (361 of 736) record no command, so the two are not comparable file for file. REQs with no test: `gz covers --json` reports 985 uncovered of 2,815, a count over all REQs the briefs declare, not the 731 first recorded, whose method is also unrecorded. RO-2 changed no REQ, no `@covers` and no event, so the trace-key figures are a re-baseline under named commands, not a change RO-2 made.

## Revision of 2026-12-07 (W35)

W35's contract amendment, ratified 2026-12-07 (operator, verbatim: *"yes, ratified"*; the contract's
[§ Rulings of 2026-12-07](harbor-pilotage-candidate-2026-10-15.md#rulings-of-2026-12-07); the dated record
[`drydock-w35-amendment.md`](drydock-w35-amendment.md) § C). A revision, W27's rung; its ledger event is
booked when this package is minted. The taxonomy's word rules apply to this page's live text (*level*,
the noun *run*, the noun *block*, *package* and *freeze* never bare; bare *order* the order level; W26,
W53 to W58, W81, W83). The dated rulings above keep their words; this section is their forward note.

**Reopened as `RP-0002`** (W34). New scope:

- one domain module of identifier value objects, one class per record kind (`REQ`, `FIX`, `TASK`, `WP`,
  `RP`, `WO`, `RO`, `RTS`, `FP`, `GZ`, `ADR`, `TAG`, `ENT`, `DSC`, `D`), each holding its prefix, minimum
  width (four digits, six for `TASK`), frozen slug, `create`, short-form resolution and numeric ordering
  (W17, W29, W30, W33, W78);
- the table of kinds derived from the classes and witnessed against the requirements model's list
  (W14, W34);
- old names resolving as aliases (`RO-n`, `WP-01`, `ORD-…`); `O2`-style sub-ids stay citations (the
  conceptual-model decision *the sub-ids are settled*); *amended 2026-12-10* (operator, verbatim
  *"A"*; the contract's § Rulings of 2026-12-10): only until the minting's act 5 rewrites each to the
  id of the record that replaces it, since no page-coined sub-id survives return to service (W90;
  § Rulings of 2026-12-07 item 15; RP-0000's sub-id line);
- findings 1 and 2's lines: the witness blind to a kind after `\b`, and the parent fields read nowhere;
- the ADR's class among the others: the decision id `ADR-nnnn-<slug>`, its short form `ADR-nnnn` and
  the edition reference `ADR-nnnn-nnn` (W17, W82), parsed and ordered here with nothing authoring or
  minting by them; the identity crossover stays `RP-0006`'s. Put at the order's opening against H2's
  RP-6 (W84) and ruled 2026-12-07, operator verbatim *"A"* (the contract's
  [§ Rulings of 2026-12-07](harbor-pilotage-candidate-2026-10-15.md#rulings-of-2026-12-07), RP-0002's
  opening).

The close of 2026-10-19 above stands on this page alone and is a discrepancy until the operator
re-attests it (W31). *"Renaming nothing before 1.0"* is withdrawn with the identifier program (W38).

*Forward note, 2026-12-07 (the W14 fold; the contract's § Rulings of 2026-12-07, items 14 to 16).*
The kinds are the requirements model's [§ 13.2](ieee/requirements-model.md#132-identifiers) table.
The dispatch id `D-<16 hex>` stays a nonce, the one named exception to W17 (W88). The module, the old
names resolving, and the one-home witness's term half each carry a blocking line under RP-0002 on
§ List of discrepancies (W89, W93).

## The identifier module's design (2026-12-07)

Drafted at `RP-0002`'s opening from whole reads of the requirements model § 13, this page, the
contract's lines under `RP-0002`, the hexagonal specification and the kernel. Measured first: no
`TAG-`, `ENT-`, `DSC-`, `ORD-`, `D-`, `FIX-`, `WO-`, `RTS-`, `FP-` or `GZ-` id is held in the ledger
or a store, the catalog holds no REQ, and the one stored package id is `WP-01-astral-toolchain` (the
store and 14 ledger events, alias `RO-9`), which becomes `RP-0009-astral-toolchain` at minting
(§ 13.3).

**Settled by canon, not put.**

- **Its place:** `gzkit/core/domain/identifiers.py`, the first module of the domain package the
  package map already names (`pyproject.toml` `[tool.py-gzkit.hexagon]`; the hexagonal
  specification § The packages: value objects live in `core/domain`).
- **Its shape:** one frozen class per kind on the kernel's `ValueObject`, built through
  `create(...) -> Self | ValidationErrors`, ordering a method on the type (§ Values, entities and
  storage).
- **What it holds:** every kind of § 13.2 and the legacy forms of § 13.3, so no grammar is left in
  another home (the identifier line's clearing condition); `core/models.py` re-exports the legacy
  bodies so its importers keep working.
- **Purity:** the module parses and recognises a short form with no outside access; finding the
  record a short form or old name names is the resolver's (`core/id_resolver.py`), handed the
  store and the ledger; the store's reader alone tolerates `WP-01` until minting re-identifies it
  (*"tolerance of old spellings lives in that adapter alone"*).
- **Widths:** `TAG`, `ENT`, `DSC`, `WP` and `ORD`'s successors move from two digits to § 13.2's
  minimum, and every slug opens with a letter (W17); only `WP-01` is held, as above.

**The order of work**, each one commit with its `Task:` trailer and a failing test first: the
module with its fifteen classes, the table of kinds derived from them and its witness against
§ 13.2; `models/catalog.py` and `events.py` reading their grammars from the module; finding 1's
blind scanner repaired and widened to the new kinds; finding 2's readers moved onto `parent_of`
with the spelling fallback counted; old names resolving (#1302), the half that needs minted
records landing with the minting; the term half of the one-home witness.

**Parents read from stored fields (task 4, 2026-12-08).** Finding 2's repair under the
operator's ruling of that day (*"A: Stored-first, one fallback (Recommended)"*; the contract's
§ Rulings of 2026-12-08). The seam gained `ancestor_of` and `ancestor_id`: the OBPI or ADR an id
belongs to, read from stored fields first at each hop (a task's `task_started` `obpi_id`, a REQ's
owning brief, an OBPI's recorded parent), an ambiguous id naming the ancestor its candidates
share, and an id the ledger never recorded reading its spelling, marked. `ledger_identity_context`
gives the ledger's half of the context and `obpi_dispatch_channel.project_identity_context` the
whole of it for a reader holding the project root. The per-hop spelling helpers became the seam's
own and the `ReqId` and `TaskId` parent properties left; spelling outside the seam is a call to
`spelled_parent` or `spelled_chain` by name, which `gz validate --id-seam` counts as a `spelling`
site against its shrink-only baseline, each row authorized in `data/waiver_identity_baseline.json`.

**Ruled.** How the table's witness runs. Put: A, a `gz validate` scope in the per-change
`gz check`, so a drift on either side is caught, its mode contract on at the operational condition
and advisory while the vessel is out of service like the other scopes (recommended); B, a unit
test, run only when a change touches its module. Operator, 2026-12-07, verbatim: *"A"*.

**The term half of the one-home witness (2026-12-08).** Under the operator's ruling of that day
(*"A"*; the contract's § Rulings of 2026-12-08), `gz validate --one-home-terms` reads § 13's
vocabulary from the requirements model on every run and refuses a definition of a units-of-work
term or a § 13.2 kind's grammar outside it, by table row, bold lead or glossary heading, a
definition linking § 13 passing as a pointer. It reads the live text by the prose fences'
convention, never the model itself, dated records or the record stores; today's 17 definitions
sit in the shrink-only `data/one_home_terms_baseline.json`. *Corrected 2026-12-10:* the 17 were
drained 2026-12-09 and the baseline is empty, and the witness reads the model too, outside § 13
and § 12's level table (the contract's § Rulings of 2026-12-09, the held definitions drained and the
model outside its home). The project glossary's half joins it
when RP-12 builds `data/glossary.json`, tracked by an `open` line under RP-12 (operator, by
selection: *"Open line, blocks (Recommended)"*).
