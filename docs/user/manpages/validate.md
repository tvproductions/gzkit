# gz validate

Validate governance artifacts against schema rules.

## Usage

```bash
gz validate [--manifest] [--documents] [--surfaces] [--ledger]
            [--instructions] [--briefs] [--personas]
            [--interviews] [--decomposition]
            [--requirements] [--commit-trailers]
            [--taxonomy] [--chores-layout] [--distribution] [--wheel-path-literals]
            [--model-class-only] [--size-limit-citations]
            [--dependency-currency-citations] [--tidy-verdict-citations]
            [--moved-fact-citations] [--agents-md-numbering-citations]
            [--campaign-credit-citations] [--harness-session-single-source]
            [--related-skill-citations] [--canon-relative-links]
            [--mode-contract-accepted]
            [--hexagon-dependencies] [--hexagon-tests]
            [--changelog]
            [--bullet-retention] [--surface-weight] [--pointer-anchors]
            [--surface-fidelity]
            [--frontmatter [--adr <ID>] [--explain <ADR-ID>]]
            [--advisor-proof-binding] [--lock-exchange-coupling] [--qc-binding] [--fidelity-presence] [--waiver-ratchet] [--config-registry] [--gate-callers] [--exemption-controls] [--population-controls] [--gate-enrollment] [--vendor-manifest]
            [--setpoint-coherence] [--rendition-freshness]
            [--rendition-floor-coherence] [--rendition-lineage]
            [--corpus-retirement-witness]
            [--invariant-coherence] [--invariant-witness] [--brief-reconcile] [--brief-structure]
            [--brief-size] [--mx-hardening] [--id-seam] [--identifier-kinds] [--one-home-terms]
            [--astral-discipline]
            [--complexity-ceiling]
            [--catalog]
            [--router-tables]
            [--kind-invariance] [--persona-witness] [--req-kind-discipline] [--brief-command-shape]
            [--status-writer-coverage]
            [--transcribed-adr-counts]
            [--tautological-test-audit]
            [--closeout-proof] [--okf-conformance] [--ontology-purity]
            [--deprecated-verb-prescription] [--how-coverage]
            [--attestation-receipts <text|@file> [--lane heavy|lite] [--kind foundation|feature]]
```

## Description

Verifies governance artifacts against their schema definitions and enforces
canonical/mirror sync parity for generated control surfaces. When no flag is
supplied, every default-tier scope runs; every other scope is explicit-tier and
runs only when its flag is named. `VALIDATOR_REGISTRY` in
`src/gzkit/commands/validate_cmd.py` is the authority for each scope's tier.
`uv run gz check` runs the default tier as its `Validate` step and some
explicit-tier scopes as steps of their own.

`--json` changes how findings are rendered, never the exit status: a scope that
fails exits with the same code in `--json` mode as in plain mode, so a caller
may read `$?` in either mode (GHI #995).

### `--attestation-receipts`

Validate ARB receipt citations in an attestation string. Argument is either
literal text or `@path` to a file whose content is the attestation. The scope
parses inline `arb-(ruff|step-<name>)-[a-f0-9]{32}` IDs, reads each receipt
from `artifacts/receipts/`, and asserts each cited receipt exists, has
`exit_status == 0`, and matches the category named adjacent to the citation.
Pair with `--lane` (default `heavy`) and `--kind` (default `feature`) so the
zero-receipts policy fails closed on heavy or foundation work and warns on
lite-non-foundation. Authored under
[ADR-0.0.24-attestation-receipt-binding](../../design/adr/foundation/ADR-0.0.24-attestation-receipt-binding/ADR-0.0.24-attestation-receipt-binding.md);
the gate's invocation point, the `arb-meta-receipt-bind-…` self-attesting
receipt family, and the failure-mode taxonomy live in
[`docs/governance/arb-middleware.md` § Receipt-binding gate](../../governance/arb-middleware.md#receipt-binding-gate).

The same gate fires pre-emission inside `gz obpi complete --attestation-text …`
and `gz adr emit-receipt … --attestor …`, so an attestation string that fails
this scope on heavy or foundation work will also fail the corresponding
completion / receipt-emission command.

#### Failure modes

| Verdict | Cause |
|---------|-------|
| `no_ids` | Attestation contains zero `arb-…` citations |
| `missing` | A cited receipt file is not present in `artifacts/receipts/` |
| `status_mismatch` | A cited receipt has `exit_status != 0` |
| `claim_mismatch` | A cited receipt's category does not match the category named adjacent to the citation (e.g. `lint:` adjacent to an `arb-step-typecheck-…` receipt) |

On heavy lane or foundation kind, any verdict other than clean exits 3
(fail-closed). On lite lane with feature kind and no security sensitivity,
the same verdicts emit a warning and the attestation still records as
narrative-only.

#### Examples

Heavy / foundation, citation resolves cleanly:

```bash
$ uv run gz validate --attestation-receipts \
    "Tests pass — full unittest sweep clean (lint: receipt arb-ruff-008dda0e47384e89bea69e3b8b5cb6d4)" \
    --lane heavy --kind foundation
✓ 1 attestation receipt(s) resolved.
$ echo $?
0
```

Heavy / foundation, narrative-only attestation (zero citations) — fail-closed:

```bash
$ uv run gz validate --attestation-receipts \
    "Implementation complete; all checks green." \
    --lane heavy --kind foundation
❌ No ARB receipt IDs cited (heavy or foundation: fail-closed).
$ echo $?
3
```

### `--lane`

Lane axis for `--attestation-receipts`: `heavy` (default) or `lite`.

### `--kind`

Kind axis for `--attestation-receipts`: `foundation` or `feature` (default).

### `--requirements`

Flags OBPI briefs whose `## REQUIREMENTS` sections contain no
`REQ-X.Y.Z-NN-MM` identifiers. Such briefs are invisible to `gz covers` and
break the REQ → test traceability chain. Added under GHI-160 Phase 6 to
prevent the governance-graph rot that surfaced in ADR-0.23.0 and the 18
ADRs using the legacy fail-closed requirements template.

### `--commit-trailers`

Flags commits that touch `src/` or `tests/` without a `Task:` trailer. The
trailer is `Task: TASK-X.Y.Z-NN-MM-PP` for OBPI-scoped work or
`Task: TASK-<slug>` for direct-fix work, with a `-#<ghi>` anchor appended
only when a GHI already exists (never file one to satisfy the trailer), and
provides the
execution-level link from a code change back to the governing REQ. Added
under GHI-160 Phase 6 against the TASK-registry bypass pattern observed
across GHI-141 through GHI-156; a default scope of `gz check`, and so of the
pre-push gate, since GHI #1017. A rule-edit commit that closes an
`eval-feedback` GHI must also carry `Eval-feedback-source:`.

The scope reads every commit the next push publishes (`@{upstream}..HEAD`),
so a non-conforming commit is caught even with a non-code commit on top of
it (GHI #1017). With no upstream (an untracked branch, CI's detached
checkout) it reads HEAD alone. Commits already on the upstream are not
re-flagged. Non-code commits (docs-only, config-only) and commits with a
valid trailer pass the check.

### `--documents`

Validates governance documents declared in the manifest (PRDs, constitutions,
ADRs) against their schemas. OBPI briefs are owned by `--briefs`. Runs under
bare `gz validate` as a default scope.

Violations include the schema's own frontmatter-field and required-section
checks, plus:

- **A canonical ADR whose frontmatter is absent** (GHI #742). Absence of
  frontmatter is not absence of the obligation: with no block to read, *no
  field can be checked at all*, so a frontmatter-keyed reader reports green
  over an artifact it never inspected. Four canonical ADRs sat in exactly that
  state. Recovery: author the block, declaring `id`, `status`, `semver`,
  `lane`, `kind`, `parent`, and `date`.
- **A canonical ADR whose frontmatter is malformed** — reported distinctly from
  absent, since the two have different repairs. The diagnostic names the cause
  (see `--taxonomy` for the shared tri-state reader's classes).

Scope is **directory placement**, matching the GHI #483 precedent: the check
binds the intent document of a canonical ADR package — the `.md` file named for
its own directory. Sidecars that legitimately carry no frontmatter stay exempt:
closeout forms, briefs under `obpis/`, audit and log files, and pool ADRs
(flat files under `pool/`). Stating the exemption as a property rather than a
list of sidecar names is deliberate — an enumeration has to be revisited every
time a package grows a subdirectory, and the omission is silent.

The audit never mutates files.

### `--taxonomy`

Enforces the ADR taxonomy contract from ADR-0.0.17: every non-pool ADR
carries `kind: foundation` or `kind: feature` in frontmatter, `foundation`
ADRs use `0.0.x` semver, `feature` ADRs use any other semver, and pool
ADRs (id prefix `ADR-pool.`) carry no `kind:` field (their kind is
derived from the id prefix). Runs under bare `gz validate` as a default
scope and is also accessible as a discrete flag for focused invocation.

Violations include:

- Pool ADR carrying a `kind:` field.
- Non-pool ADR missing `kind:`.
- `kind: foundation` paired with a non-`0.0.x` semver.
- `kind: feature` paired with a `0.0.x` semver.
- Any `kind:` value other than `foundation` or `feature` on a non-pool ADR.
- **An ADR whose frontmatter cannot be read at all** (GHI #736). An
  unreadable package is a finding, never a skip: "cannot read" must not
  resolve to "nothing to check". Causes are a BOM-less UTF-16/32 rendering
  (which decodes as UTF-8 *successfully* into a string containing NUL), an
  invisible line separator before the block (VT, FF, NEL, U+2028, …), or an
  opening `---` with no closing `---`. The diagnostic names which. Recovery:
  re-save as UTF-8 without a BOM and without invisible separators.

A frontmatter-*less* ADR is **not** a violation here — `absent` and
`malformed` are different answers, and the `absent` half is owned by
`--documents` (GHI #742), which fails closed on it for canonical ADR intent
documents. Reading is done by the shared tri-state
reader in `gzkit.frontmatter`, which the `adr_created` ingresses
(`gz register-adrs`, first-run `gz init`) consult through the same predicate,
so this audit and those membranes can no longer disagree about whether a
package has a `kind:`.

The audit never mutates files.

### `--surfaces`

The surfaces scope enforces three contracts:

1. **Existence and shape** — required control surface files exist and their
   YAML frontmatter + required headers validate against the schema.
2. **Frontmatter models** — SKILL.md and `.github/instructions/*` frontmatter
   validate against the canonical Pydantic models.
3. **Canonical sync parity** — every generated surface file (`AGENTS.md`,
   `CLAUDE.md`, `.claude/rules/**`, `.claude/hooks/**`, `.claude/skills/**`,
   `.agents/skills/**`, `.claude/personas/**`, `.agents/personas/**`,
   `.github/discovery-index.json`, `.claude/settings.json`, and the nested
   `AGENTS.md`/`CLAUDE.md` projections) must match what `sync_all()` would
   write for the current
   canonical state. Hand edits to generated surfaces surface as drift findings
   pointing at `uv run gz agent sync control-surfaces` for repair.

Sync parity is checked via a snapshot-sync-compare-restore protocol: the
validator reads each tracked surface, runs `sync_all()` in place, compares the
regenerated content to the snapshot, and restores the pre-check state. From
the caller's perspective the check is non-mutating. The operational
`- **Updated**: YYYY-MM-DD` line in `AGENTS.md` is normalized before
comparison so stale sync timestamps never trigger false drift.

### `--frontmatter`

Validates the four governed frontmatter fields (`id`, `parent`, `lane`,
`status`) on every ADR and OBPI file against the ledger's artifact graph.
Keys lookups on filesystem path only — never on frontmatter `id:` (that
pattern reproduces GHI #166). The check uses the same canonical ledger
semantics API that `gz adr report` uses, so drift reported by this scope
is the same drift the operator sees in the report surface.

Ungoverned frontmatter keys (`tags:`, `related:`, any key outside the
four governed fields) are ignored. The validator never mutates files —
reconciliation belongs to `gz chores run frontmatter-ledger-coherence`
(ADR-0.0.16 / OBPI-03). Exits 3 on drift per CLI doctrine 4-code map.

#### `--adr <ID>`

Scopes `--frontmatter` validation to one ADR (and its child OBPIs).
Useful for iterating on a single artifact without reprinting repo-wide
drift.

#### `--explain <ADR-ID>`

Prints step-by-step remediation per drifted field for the named ADR.
Every drifted field gets a one-line recovery command naming an executable
`gz` verb (`gz register-adrs`, `gz adr promote`,
`gz chores run frontmatter-ledger-coherence`). Never suggests hand-editing
frontmatter — frontmatter is L3 derived state, not a source of truth.

#### Examples

```bash
# Repo-wide frontmatter coherence check
gz validate --frontmatter

# Machine-readable drift report (emits drift[] array in payload)
gz validate --frontmatter --json

# One ADR at a time
gz validate --frontmatter --adr ADR-0.1.0

# Remediation guidance for a drifted ADR
gz validate --frontmatter --explain ADR-0.1.0
```

### `--chores-layout`

Enforces the chores-tree layout invariant from
[ADR-0.0.21](../../design/adr/foundation/ADR-0.0.21-chores-as-gzkit-surface/ADR-0.0.21-chores-as-gzkit-surface.md).
Walks the working tree and flags any `CHORE.md` or `acceptance.json` file
located outside the two chore roots — `.gzkit/chores/` (the canonical
authoring source, or the configured `paths.chores` value) and
`src/gzkit/chores/` (its generated package copy, shipped in the wheel).

Stray files outside those roots reproduce the pre-ADR-0.0.21 layout this
audit exists to close. The walk skips `.git/`, `__pycache__/`, `.venv/`,
`dist/`, `build/`, `node_modules/`, and any dotfile-hidden path. Explicit
exemptions live in `data/chores_layout_waivers.json` — waiver drift across
ADRs requires an explicit add rather than a silent skip.

```bash
# Fail-closed audit
gz validate --chores-layout

# Machine-readable result
gz validate --chores-layout --json
```

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Clean tree (or all violations waived) | — |
| 3 | One or more unwaived stray `CHORE.md` / `acceptance.json` | Move the file under `.gzkit/chores/<slug>/` or the configured `paths.chores` (sync writes the package copy of a canonical-class chore), or add an explicit waiver entry |

### `--bullet-retention`

Enforces ADR-0.0.33 Invariant 1 (**tier-scoped** per the § Amendment 2026-06-03,
realized by OBPI-0.0.37-25): every bullet in
`docs/governance/advisory-rules-audit.md` classified **Mechanical** or
**Promotable** has its retention enforced according to its corpus tier.

The check reads the scorecard's pipe-delimited table, extracts the rule text
from each row, normalizes whitespace and leading markdown bullet markers, and
resolves each enforced bullet's **tier** from the append-only corpus store
(`.gzkit/corpus/<surface>.jsonl`). A bullet maps to the first corpus entry whose
text contains it; a bullet that maps to no corpus entry uses the conservative
**invariant** fallback. **Judgment** and **Ambiguous** bullets are not enforced.

| Tier | Retention contract | Fail-closed when |
|------|--------------------|------------------|
| `invariant` (and the unknown-tier fallback) | The Era-1 verbatim contract: the normalized bullet text MUST be a substring of the normalized per-turn surface corpus (`AGENTS.md`, `CLAUDE.md`, `.claude/rules/**`). | The bullet is absent/altered in the rendered surface. |
| `compressible` | Retention is witnessed, not verbatim: the bullet's surface MUST carry a valid advisor-QC information-retention witness — the latest `rendition_advisor_verdict` ledger event for the surface, whose `arb-step-judge-*` receipt exists with `exit_status == 0` (the receipt the operator cites in the corpus attestation; ADR-0.0.39, OBPI-0.0.37-24). A reworded/combined compressible bullet that carries the witness does NOT fail. | No verdict event for the surface, the receipt is missing, or `exit_status != 0` — retention is unwitnessed. The compressible tier is not an unconditional escape from retention. |

A violation emits `ValidationError(type="bullet_retention")` naming the bullet,
its source classification, the tier-specific reason, and the governed recovery
step. Exit 3 on any violation; exit 0 when the surface is clean.

**Classification source (ADR-0.35.0 § Decision item 9, OBPI-0.35.0-10).** In a
project with a section-ownership declaration (`.gzkit/ownership/<surface>.json`)
every scorecard row names its source in the Notes column, inside one code span:

```text
source=<path>[#<section-id>] [entry=<entry-id>]
```

| Row's attributed source | Classification read from | Retained against |
|-------------------------|--------------------------|------------------|
| A `corpus-owned` section of an enrolled surface | The cited entry's `CorpusEntry.classification`; the row's Score cell does not bind | The per-turn surface, by the entry's tier |
| An `unowned` section, a rule file, or any other file | The row's Score cell | The per-turn surface, by tier (unchanged) |
| A `.gzkit/skills/*/SKILL.md` or an ADR file under `docs/design/adr/` | The row's Score cell | That source file's own text (GHI #939) |

Exactly one surface classifies a row. A row's identity is its scorecard section
id plus its row number. A rule table (`| # | Rule | Score | ... |`) runs to its
first blank line or heading, and every line of it is a row: one the audit cannot
read (no leading pipe, no number, no rule text or no bold score) fails closed and
is never skipped. Write a literal pipe inside a cell as `\|`. A score cell is read
by the bold class it leads with; text after it only qualifies the score.

An enrolled project pins its row identities in
`data/advisory_scorecard_identities.json`, as
`{"identities": ["<section-id> #<row>", ...]}`. The audit holds the rows it read
against that list and fails closed in four cases: a pinned identity it no longer
reads, whatever became of the row; a row that is not pinned; a pinned file that is
missing or unreadable, in which case the error lists the identities read now; and
the scorecard itself being absent while any identity is pinned. The pinned file
alone decides whether this check runs: a project whose file lists any identity,
or whose file cannot be read, is held to it whatever the scorecard, the ownership
declarations or the attributions say, so emptying the scorecard or replacing it
with prose fails closed on every pinned row. A file that lists no identity pins
nothing. A project with no scorecard and nothing pinned has nothing to audit. Add
a row's identity in the commit that adds the row. Deleting an identity removes a
row from the audited population, so it follows an operator ruling.

A file the audit cannot decode as UTF-8 is reported, never raised. An undecodable
scorecard fails closed naming the scorecard, in any project. An undecodable pinned
file is an unreadable pinned file. An undecodable per-turn surface file, attributed
source file or advisor-QC receipt retains or witnesses nothing, so the rows that
depend on it fail closed.

A row with no attribution, a duplicated identity, a
section the declaration does not name, or an entry id that is retired, unknown
or addressed to another section fails closed and is never answered from the
scorecard instead. A corpus-owned section whose live entries still carry the
capture default `Ambiguous` fails closed naming each entry. When the scorecard
and the corpus disagree on an owned row, the corpus value binds and the
disagreement is printed as an advisory; it does not change the exit code. A
project with no pinned identity, no ownership declaration and no attributed row
keeps the audit described above, with the scorecard classifying every row.

```bash
# Audit the per-turn surface against the advisory scorecard (tier-scoped)
uv run gz validate --bullet-retention
```

**Clean state:**

```
$ uv run gz validate --bullet-retention
Validated: bullet_retention

✓ All validations passed (1 scopes).
$ echo $?
0
```

**Corpus-owned bullet the scorecard scores Judgment, absent from the surface**
(the corpus class enforces it, and the disagreement is reported):

```
$ uv run gz validate --bullet-retention
[advisory] bullet-retention: scorecard row agent-contract #1 scores 'Judgment' but corpus entry 'corpus-owned-section-0001' classifies it 'Mechanical'; the corpus value binds (ADR-0.35.0 § Decision item 9). Reconcile the row's Score in docs/governance/advisory-rules-audit.md or the entry in .gzkit/corpus/AGENTS.md.jsonl so the two agree.
Validated: bullet_retention

❌ Validation failed with 1 error(s):

   → [bullet_retention] docs/governance/advisory-rules-audit.md
    Bullet-retention violation: invariant-tier 'Mechanical' bullet not found
verbatim in per-turn surface.
  Bullet: 'use uv run for commands'
  Classification source: corpus entry 'corpus-owned-section-0001' (section
'owned-section' of AGENTS.md is corpus-owned; ADR-0.35.0 § Decision item 9).
  Why: ADR-0.0.33 Invariant 1 requires invariant-tier content to render verbatim
at every setpoint (tier-scoped amendment 2026-06-03).
  Fix: restore the bullet text verbatim to AGENTS.md/CLAUDE.md/.claude/rules, or
re-classify it compressible in the corpus and record an advisor-QC verdict.
  Source: docs/governance/advisory-rules-audit.md
$ echo $?
3
```

**Corpus-owned section still carrying the capture default:**

```
$ uv run gz validate --bullet-retention
Validated: bullet_retention

❌ Validation failed with 1 error(s):

   → [bullet_retention] docs/governance/advisory-rules-audit.md
    Bullet-retention classification violation: corpus-owned section
'owned-section' of 'AGENTS.md' carries the capture default 'Ambiguous' on:
corpus-owned-section-0001.
  Why: ADR-0.35.0 § Decision item 9 — owning a section makes its entries'
classification binding, so an unreviewed capture default may not author a gate
verdict.
  Fix: for each entry run `uv run gz content retire AGENTS.md --entry <id>
--reason "<why>"`, capture the reviewed class with `uv run gz content remember
AGENTS.md --section owned-section --text "<text>" --classification
<Mechanical|Promotable|Judgment>`, publish with `uv run gz content land
AGENTS.md`, then re-run `uv run gz validate --bullet-retention`.
  Source: docs/governance/advisory-rules-audit.md
$ echo $?
3
```

**Skill-sourced Mechanical row absent from its skill file:**

```
$ uv run gz validate --bullet-retention
Validated: bullet_retention

❌ Validation failed with 1 error(s):

   → [bullet_retention] docs/governance/advisory-rules-audit.md
    Bullet-retention violation: 'Mechanical' scorecard row agent-contract #2 is
not found verbatim in its attributed source '.gzkit/skills/demo/SKILL.md'.
  Bullet: 'name the verb before the flag'
  Why: ADR-0.0.33 Invariant 1, source-aware per OBPI-0.35.0-10 (GHI #939) — a
skill- or ADR-sourced discipline is retained against that source's own text and
is never exempt.
  Fix: restore the bullet text verbatim to .gzkit/skills/demo/SKILL.md, or
correct the row's `source=` attribution, then re-run `uv run gz validate
--bullet-retention`.
  Source: docs/governance/advisory-rules-audit.md
$ echo $?
3
```

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Surface is clean — every enforced bullet satisfies its tier-scoped retention contract | — |
| 3 (mapping) | A row has no `source=` attribution, a duplicated identity, an undeclared section, or an entry id that is retired, unknown or in another section | Record `source=<path>#<section-id> entry=<entry-id>` in the row's Notes column, taking the live entry id from `.gzkit/corpus/<surface>.jsonl`, then re-run |
| 3 (ownership) | An enrolled surface's ownership declaration or corpus cannot be loaded | Repair the surface as the finding's detail directs, then re-run |
| 3 (capture default) | A corpus-owned section has a live entry classified `Ambiguous` | Retire the entry, capture the reviewed class, land the surface, refresh the row's `entry=` id, then re-run |
| 3 (declared source) | A row attributed to a skill or ADR file names a missing file, or its Mechanical/Promotable text is absent from that file | Restore the text to the source, or correct the row's `source=` attribution, then re-run |
| 3 (invariant tier) | One or more invariant-tier Mechanical/Promotable bullets absent from per-turn surface | Restore the missing bullet text verbatim to `AGENTS.md`, `CLAUDE.md`, or a `.claude/rules/*.md` file, then re-run |
| 3 (compressible tier) | One or more compressible-tier bullets lack a valid advisor-QC retention witness | Record the verdict with `uv run gz content advise-rendition <surface> --score <0.0-1.0> --explanation "<reasoning>"`, cite the receipt in the corpus attestation, then re-run |

### `--surface-weight`

Enforces ADR-0.0.33 Invariant 2: the per-turn surface corpus (`AGENTS.md`,
`CLAUDE.md`, `.claude/rules/**`) does not grow past the direction-binding
floor snapshot in `data/surface_weight_floor.json`.

Band constants (pinned by ADR-0.0.33 Decision):

| Band | Range | Exit Code |
|------|-------|-----------|
| Green | ≤ 3000 lines | 0 (clean) |
| Yellow | 3001–3400 lines | 3 unless an active waiver in `data/surface_weight_waivers.json` covers the delta |
| Red | > 3400 lines | 3 — no waiver dispensation |

The validator also detects **floor drift**: if the floor snapshot timestamp
predates the most recent `surface_weight_recalibrated` ledger event by more
than 24 hours, the check exits 3 citing drift. Floor recalibration is a
ledger event; silent floor mutation is never permitted.

```bash
# Check surface weight against the floor snapshot
uv run gz validate --surface-weight
```

#### `--recalibrate`

Re-snapshots `data/surface_weight_floor.json` to the measured corpus and
appends the witnessing `surface_weight_recalibrated` ledger event. Requires
`--surface-weight`; both `--attestor` and `--reason` are required and fail
closed when empty (exit 1, no write to either surface). `--attestor` defaults to
`authorship.attestor_handle` in `.gzkit.json` when set (GHI #1036).

This is the producer ADR-0.0.33 § Anti-Patterns item 3 requires — *"Band
changes are ledger events, not config tweaks."* Before GHI #791 the event had
no producer at all: this manpage and the validator's own recovery prose both
named `gz adr emit-receipt`, whose `--event` is a closed enum of
`{completed, validated, closed}`.

The two writes are one fail-safe-ordered transaction: **the floor is written
before the event is appended.** A failed append leaves a green gate and a
re-runnable command; the reverse order would strand a red gate that only
hand-editing the ledger could clear, which is forbidden.

```bash
uv run gz validate --surface-weight --recalibrate \
  --attestor "g0" --reason "bands raised to 3000/3400; corpus at ceiling"
```

**Clean state (corpus at or below floor):**

```
$ uv run gz validate --surface-weight
Validated: surface_weight

✓ All validations passed (1 scope).
$ echo $?
0
```

**Yellow-band violation (no active waiver):**

```
$ uv run gz validate --surface-weight
Validated: surface_weight

❌ Validation failed with 1 error(s):

   → [surface_weight] data/surface_weight_floor.json
    Surface weight in yellow band: 3050 lines (delta +450 from floor 2600).
    Yellow band (3001–3400) requires an active waiver.
    Add an entry to data/surface_weight_waivers.json or reduce the surface corpus.
$ echo $?
3
```

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Corpus at or below floor, or waiver covers yellow-band delta | — |
| 1 | `--recalibrate` without `--surface-weight`, or empty `--attestor` / `--reason` | Re-run scoped, with both fields supplied |
| 3 | Corpus in yellow band without active waiver | Update the covering waiver in `data/surface_weight_waivers.json` (the list is shrink-only — see `--waiver-ratchet`) or reduce corpus size |
| 3 | Corpus in red band (> 3400) | Reduce corpus size; no waiver dispensation in red band |
| 3 | Floor drift detected | Run `uv run gz validate --surface-weight --recalibrate --attestor "<name>" --reason "<evidence>"` |
| 3 | Band drift detected — the `_GREEN_CEILING` / `_YELLOW_CEILING` constants disagree with the most recent `surface_weight_recalibrated` event | Either re-witness with `--recalibrate` (if the band change was intended), or revert the constants to the witnessed values (if it was not) |

### `--pointer-anchors`

Enforces ADR-0.0.33 Invariant 3: every `> See [path#anchor]` blockquote
pointer in the per-turn surface corpus (`AGENTS.md`, `CLAUDE.md`,
`.claude/rules/**`) must resolve, and every destination must carry a
matching `<!-- lifted-from: <source-path>#<anchor> -->` back-pointer.

The validator parses each blockquote line containing the `See` keyword,
extracts every `(path#anchor)` markdown link target, then for each:

1. Confirms the destination file exists on disk.
2. Computes mkdocs-compatible heading slugs in the destination and asserts
   the anchor resolves to one.
3. Reads the destination content and asserts it contains a
   `<!-- lifted-from: -->` HTML comment (indicating it knows it carries
   lifted content from a forward pointer).

Any failed check emits a `ValidationError(type="pointer_anchors")` naming
both halves of the broken link: the source file plus line number, and the
unresolvable destination path/anchor or missing back-pointer.

Scope: only blockquote (`> ...`) lines containing the `See` keyword are
checked. Regular inline markdown links and unrelated blockquotes are
ignored — this matches the canonical `> See [...]` pointer style used
throughout `AGENTS.md` and the `.claude/rules/**` corpus, and is the
attested scope of REQ-0.0.33-03-04.

**Reverse arm (GHI #933).** The same scope also walks every
`<!-- lifted-from: <origin>#<anchor> -->` declaration under
`docs/governance/**` and asserts, for each: the origin file exists; the
anchor resolves to a heading in the declaring page; and the origin carries a
link to that page with that anchor, resolved relative to the origin's own
directory. Any `[...](path#anchor)` link at the origin satisfies the reverse
relationship, prose or blockquote — the reverse arm asks whether the lift is
still pointed at, while the pointer's shape stays the forward arm's question.
The doctrine's literal format example, `<path>#<anchor>`, is excluded
exactly; any other declaration naming a missing origin is a finding. A
reverse-arm finding is reported against the declaring page and carries the
recovery step: restore the pointer at the origin's canonical source (for
`AGENTS.md`, the corpus, via `gz content remember`, `gz content land`, then
`gz agent sync control-surfaces`, because this audit reads the played-back file),
or retire the declaration if the lift was undone.

```bash
# Check pointer integrity across the per-turn surface
uv run gz validate --pointer-anchors
```

**Clean state (all pointers resolve, every destination carries a back-pointer):**

```
$ uv run gz validate --pointer-anchors
Validated: pointer_anchors

✓ All validations passed (1 scope).
$ echo $?
0
```

**Unresolved anchor:**

```
$ uv run gz validate --pointer-anchors
Validated: pointer_anchors

❌ Validation failed with 1 error(s):

   → [pointer_anchors] AGENTS.md
    Pointer anchor unresolved: AGENTS.md:42 ->
    docs/governance/agent-contract-rationale.md#missing-section
    (no heading slugifies to 'missing-section' in
    docs/governance/agent-contract-rationale.md)
$ echo $?
3
```

**Missing back-pointer:**

```
$ uv run gz validate --pointer-anchors
Validated: pointer_anchors

❌ Validation failed with 1 error(s):

   → [pointer_anchors] AGENTS.md
    Missing back-pointer: destination
    docs/governance/agent-contract-rationale.md (referenced by
    AGENTS.md:42#stdlib-first-doctrine--rationale) lacks
    `<!-- lifted-from: -->` comment
$ echo $?
3
```

**Orphaned back-pointer (reverse arm; observed 2026-09-07 before the GHI #933
content repair, one of three identical findings):**

```
$ uv run gz validate --pointer-anchors
Validated: pointer_anchors

❌ Validation failed with 3 error(s):

   → [pointer_anchors] docs/governance/agent-contract-rationale.md
    Orphaned back-pointer: docs/governance/agent-contract-rationale.md:471 names
    AGENTS.md#stdlib-first-doctrine--rationale but AGENTS.md carries no link to
    docs/governance/agent-contract-rationale.md#stdlib-first-doctrine--rationale.
    Invariant 3 (docs/governance/agent-control-surface-fidelity-doctrine.md)
    requires the origin to carry the forward pointer for every lift it declares.
    ...
$ echo $?
3
```

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | All blockquote-See pointers resolve, every destination carries a back-pointer, and every `lifted-from` declaration under `docs/governance/**` is pointed at by its origin | — |
| 3 | One or more pointers unresolved (path missing or anchor not present) | Fix the link target or add the heading to the destination |
| 3 | Destination referenced by forward pointer lacks `<!-- lifted-from: -->` back-pointer | Add `<!-- lifted-from: <source-path>#<anchor> -->` to the destination file |
| 3 | A `lifted-from` declaration names a missing origin, an anchor its own page lacks, or an origin carrying no link back to it | Restore the pointer at the origin's canonical source, or retire the declaration if the lift was undone |

### `--vendor-manifest`

Validates `data/vendor-manifest.json` against `src/gzkit/schemas/vendor_manifest.json`
and checks that every declared `content_type_routes` entry maps to at least one vendor
mirror. Exits 3 when any registered content type is missing from the manifest or when
the manifest fails JSON Schema validation (ADR-0.0.34 OBPI-08).

**When to use:** After editing `data/vendor-manifest.json`, adding a new content type
to the registry, or verifying the render pipeline's routing is schema-consistent.

```bash
uv run gz validate --vendor-manifest
```

**Examples:**

```text
$ uv run gz validate --vendor-manifest
Validated: vendor_manifest
```

```text
$ uv run gz validate --vendor-manifest
❌ Validation failed with 1 error(s):

   → data/vendor-manifest.json
    Vendor manifest missing content_type_routes entry for: NewContentType
```

**Exit codes:**

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Manifest validates clean | — |
| 3 | Schema violation or missing content-type route | Add the missing entry to `data/vendor-manifest.json` |

### `--setpoint-coherence`

Validates that every `(content_type, vendor)` pair declared in
`data/vendor-manifest.json` `content_type_routes` carries a legal declared
compression setpoint in `content_type_temperatures`. Legal tokens are `lite`,
`medium`, and `heavy`. Exits 3 when a routed pair has no declared setpoint, when
a declared token is illegal, or when the manifest is missing or malformed
(OBPI-0.0.37-20).

The setpoint is the compression target the authoring-time composer drives toward
(ADR-0.0.37 § Decision Re-Alignment, re-aimed mechanism part 2); this gate
asserts the declaration surface is coherent before the composer that consumes it
is built. Achieved byte size is an output, never a hand-tuned input.

**When to use:** After editing `content_type_routes` or
`content_type_temperatures` in `data/vendor-manifest.json`, or after adding a new
content type or vendor route.

```bash
uv run gz validate --setpoint-coherence
```

**Examples:**

```text
$ uv run gz validate --setpoint-coherence
Validated: setpoint_coherence
```

```text
$ uv run gz validate --setpoint-coherence
❌ Validation failed with 1 error(s):

   → data/vendor-manifest.json
    (Bullet, claude) is routed in content_type_routes but has no declared setpoint in content_type_temperatures; declare a compression target (['heavy', 'lite', 'medium']) for the pair (OBPI-0.0.37-20).
```

**Exit codes:**

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Every routed pair has a legal declared setpoint | — |
| 3 | A routed pair lacks a setpoint, an illegal token, or the manifest is missing/malformed | Declare a legal setpoint (`lite`/`medium`/`heavy`) for the pair in `content_type_temperatures` |

### `--kind-invariance`

Validates that every ADR marked `kind: foundation` carries a substantive
`## Why foundation tier?` section in its design rationale. Foundation-kind ADRs
set system invariants and identity-shaping facts; the Why-foundation-tier
section explicitly states the architectural justification for foundation status
and articulates why this policy must survive across releases. Enforced under
ADR-0.0.35 (Foundation-Kind Doctrine).

**When to use:** After promoting a pool ADR to foundation kind, or as part of a
`gz check` validation sweep to audit tier-consistency.

```bash
uv run gz validate --kind-invariance
```

**Examples:**

```text
$ uv run gz validate --kind-invariance
Validated: kind_invariance
```

```text
$ uv run gz validate --kind-invariance
❌ Validation failed with 1 error(s):

   → docs/design/adr/foundation/ADR-0.0.35/ADR-0.0.35.md
    Foundation-kind ADR missing ## Why foundation tier? section
```

**Exit codes:**

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | All foundation ADRs have Why-foundation-tier section | — |
| 1 | Parsing or discovery error; foundation ADR missing the section | Add `## Why foundation tier?` section to the ADR and document the architectural justification |

### `--persona-witness`

Validates that every canonical ADR under `docs/design/adr/foundation/` and
`docs/design/adr/pre-release/` carries an authored `## Persona` section.
`AGENTS.md` § Persona declares *"Every agent frame MUST include a Persona"*; this
scope is the witness for that MUST. It is the counterpart of `--kind-invariance`,
which enforces the sibling `## Why foundation tier?` section — but persona is
kind-independent, so enumeration spans both tiers rather than `foundation/` alone.

A body fails when it carries no authored content: empty, a placeholder token
(`TBD`, `TODO`), an unfilled `_[Author: ...]_` prompt or HTML author-prompt
comment, or unsubstituted template residue such as `{persona}`. Scaffolding is
*removed* before the substance test rather than merely searched for, so prose
that happens to contain a brace token or an inline comment still passes.

Pre-cutover population is booked in `data/persona_grandfather.json` (44 entries
at cutover, 42 of them Validated or Completed). The roster is shrink-only — never
add an entry to silence a fresh violation. An absent or unreadable manifest
exempts nothing.

**When to use:** After authoring a new ADR, or as part of a `gz check` sweep.

```bash
uv run gz validate --persona-witness
```

**Examples:**

```text
$ uv run gz validate --persona-witness
Validated: persona_witness

✓ All validations passed (1 scopes).
```

```text
$ uv run gz validate --persona-witness
❌ Validation failed with 1 error(s):

   → docs/design/adr/pre-release/ADR-0.36.0-example/ADR-0.36.0-example.md
    ADR has a `## Persona` section but its body carries no authored content
```

**Exit codes:**

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Every non-grandfathered ADR carries an authored Persona | — |
| 3 | One or more ADRs are missing the section or carry an unauthored body | Author the behavioral identity for agents working on that ADR; `uv run gz personas list` for reusable definitions |

### `--receipt-shape`

Validates every `obpi_receipt_emitted` event in `.gzkit/ledger.jsonl` against the
ADR-0.0.36 receipt-shape requirements. The cutoff date is read from the ADR-0.0.36
frontmatter `date:` field (currently 2026-04-26).

Three deprecated shapes are rejected on post-cutoff receipts:

1. `attestation_requirement: optional` — universal attestation is required; use `required`.
2. `obpi_completion` value without the `attested_` prefix (e.g., `completed`) — use
   `attested_completed`.
3. `attestor` matching `^agent:` (case-insensitive) — attestor must be a human identity.

**Pre-cutoff receipts with deprecated shapes** are handled as follows:

- If `data/historical_self_close_waivers.json` is present and the receipt ID appears
  in its `waivers` list → silent pass (waivered).
- If the waiver file is absent → warn-only, no policy-breach errors returned.
- If the waiver file is present but the receipt is not listed → fail-closed.

Pre-cutoff waivers are registered under OBPI-0.0.36-04.

**When to use:** Run after emitting new receipts, or as part of a governance sweep to
ensure the ledger contains no deprecated attestation shapes since the ADR-0.0.36 cutoff.
Also wired into `gz check`.

```bash
uv run gz validate --receipt-shape
```

**Examples:**

```text
$ uv run gz validate --receipt-shape
Validated: receipt_shape

✓ All validations passed (1 scope).
$ echo $?
0
```

```text
$ uv run gz validate --receipt-shape
Validated: receipt_shape

❌ Validation failed with 1 error(s):

   → [receipt_shape] obpi-receipt-abc123
    Post-cutoff receipt 'obpi-receipt-abc123' has deprecated attestor: 'agent:claude-code'
    (matches ^agent: pattern). Attestor must be a human identity per ADR-0.0.36.
    Recovery: re-emit the receipt with a human attestor.
$ echo $?
3
```

**Exit codes:**

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | All post-cutoff receipts use canonical shapes; pre-cutoff receipts are waivered or absent | — |
| 3 | Post-cutoff receipt has a deprecated shape, or pre-cutoff receipt is not waivered when a waiver file is present | Re-emit the receipt with the canonical shape, or register the legacy receipt ID in `data/historical_self_close_waivers.json` (OBPI-0.0.36-04) |

### `--surface-fidelity`

Composite scope: runs the three live surface-fidelity invariants in declared
order (`bullet_retention` → `surface_weight` → `pointer_integrity`) and
aggregates their `ValidationError` lists. Invariant 4 (`scenario_reachability`)
was retired 2026-07-25 (ADR-0.0.33 § Amendment (2026-07-25)). The exit code is
the worst of the three — if any constituent exits 3, the composite exits 3. No
masking.

**When to use:** Run after editing `AGENTS.md`, `CLAUDE.md`, or any file in
`.claude/rules/**` to verify the full fidelity doctrine in one pass. Also
wired into `gz check` (step "Surface fidelity") and the pre-commit cheap
subset (invariants 1, 2, 3 — Invariant 4 was retired 2026-07-25, so the
subset is now the whole set; see ADR-0.0.33 § Amendment (2026-07-25)).

```bash
# Run the full composite
uv run gz validate --surface-fidelity
```

**Examples:**

```text
$ uv run gz validate --surface-fidelity
Validated: surface_fidelity
```

```text
$ uv run gz validate --surface-fidelity
Validated: surface_fidelity

❌ Validation failed with N error(s):

   →  docs/governance/advisory-rules-audit.md
    Bullet-retention violation: 'Mechanical' bullet not found verbatim in per-turn surface.
  Bullet: '<bullet text>'
  Source: docs/governance/advisory-rules-audit.md
```

**Exit codes:**

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | All three live invariants clean | — |
| 1 | Non-policy-breach errors (e.g. pointer_anchors) | Fix unresolved lift pointers |
| 3 | Policy breach (bullet_retention or surface_weight violations) | Fix the flagged bullet or waive the surface weight per ADR-0.0.33 |

### `--distribution`

Static T0 distribution invariant audit (ADR-0.0.32-07). Verifies that every
file in a packaged surface tree (`src/gzkit/skills/`, `src/gzkit/rules/`,
`src/gzkit/personas/`, `src/gzkit/templates/`, `src/gzkit/chores/`, and any surface tracked by
`data/distribution_baseline_manifest.json`) is wheel-deliverable — i.e.,
shipped by the uv_build wheel `pyproject.toml` declares AND present in the
baseline manifest.

uv_build has no wheel includes: the wheel is the module under
`[tool.uv.build-backend]` `module-root` / `module-name` minus its
`source-exclude` and `wheel-exclude` patterns and uv's own (`__pycache__`,
`*.pyc`, `*.pyo`). Excludes are unanchored, matching at any depth with their
children; an anchored exclude (leading `/`) exits 2, because uv 0.13.1 removed
nothing for one and no reading of it is verified. A project not built by
uv_build ships nothing the audit can model. The prediction matched a real
`uv build` file for file (877 files) when it landed on 2026-10-22.

The check is **purely static**: no wheel build, no `uv build` subprocess.
Inputs are `pyproject.toml` (parsed via stdlib `tomllib`),
`data/distribution_baseline_manifest.json`, and on-disk file walks.

#### Drift classes

| Class | Meaning |
|-------|---------|
| `ON_DISK_NOT_INCLUDED` | File exists under a canonical surface tree but the wheel does not ship it; the report names the exclude that removed it, or that it sits outside the module root. Resolution: narrow that exclude, or move the file under the module root. |
| `BASELINE_NOT_ON_DISK` | Baseline manifest names a file that does not exist on disk. Resolution: restore the missing file or remove the entry from `data/distribution_baseline_manifest.json`. |
| `ON_DISK_NOT_BASELINE` | File exists on disk and the wheel ships it but it is absent from the baseline manifest. Resolution: add the entry to `data/distribution_baseline_manifest.json`. |

#### Exit codes

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | No drift — all three inputs agree | — |
| 2 | System/IO error — `pyproject.toml` is malformed or missing, an exclude is anchored, or baseline manifest is missing or unparseable | Fix the TOML/JSON syntax, unanchor the exclude, or restore the missing file |
| 3 | Policy breach — one or more drift violations detected | See per-violation report; narrow the named exclude or update the baseline manifest |

#### Examples

```bash
# Run the distribution audit
uv run gz validate --distribution

# Machine-readable output
uv run gz validate --distribution --json
```

### `--wheel-path-literals`

Fails closed when wheel-shipped instruction text names a path only its authoring
environment can resolve (GHI #900). Runs in the **default** `gz check` scope, so
the flag is for scoping a single run rather than for switching the check on.

`--distribution` proves the canonical surfaces *arrive* byte-for-byte. It says
nothing about whether the instruction those bytes carry can **resolve** for the
adopter they were delivered to: four shipped files told a reader to open a path
that existed on one laptop while the delivery gate read green throughout.

**Scope** — every `.md` the uv_build wheel ships, read from the same
prediction `--distribution` reads, so witness scope cannot drift from delivery
scope. Shipped `.py` and `.json` are out of scope: they are
code and data, not steps a reader resolves.

#### What fails closed

| Root | Example shape |
|------|---------------|
| A named user's home | `/Users/<name>/…`, `/home/<name>/…` |
| A Windows drive | `<Drive>:\…`, `<Drive>:/…` |
| Machine provisioning | `/opt/…`, `/srv/…`, `/mnt/…` |

Deliberately **not** flagged: `~/` and `$HOME/` expand per reader and are the
remedy this check steers toward; `/tmp`, `/usr`, `/var` and `/private` resolve
on every POSIX machine. A machine-specific path under one of those roots is
therefore uncaught — a stated limit, not an implied one.

#### Exit codes

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Every delivered instruction resolves for its reader | — |
| 1 | A delivered instruction names an environment-rooted path | Replace it with a reader-supplied override (an env var carrying **no** default), a repo-relative path, or a `$HOME`/`~` form — and move the surrounding prose with it, so a step that becomes unsatisfiable says so instead of silently skipping |

Measured, not transcribed: a planted violation in a wheel-shipped `SKILL.md`
exits **1** here and is reported with `path:line` attribution by `gz check`. The
neighbouring sections' `3` belongs to scopes that own their own exit lifecycle;
this scope reports through the aggregate run.

#### Examples

```bash
# Scope a run to this check alone
uv run gz validate --wheel-path-literals

# Machine-readable output
uv run gz validate --wheel-path-literals --json
```

Rule home: `.gzkit/rules/cross-platform.md` § Delivered path literals.

### `--model-class-only`

Fails closed when rule, skill or agent canon names a Claude model by a
versioned ID instead of its class (GHI #1284). Runs in the **default** `gz check`
scope, so the flag is for scoping a single run.

A versioned ID goes stale at the next model launch, and nothing notices: the
model-selection rule's own class-to-ID mapping kept `claude-haiku-4-5` a release
after Haiku moved on. Canon names the class (`haiku`, `sonnet`, `opus`, `fable`)
and the harness resolves it to the current model at dispatch.

**Scope** — every file under `.gzkit/rules/`, `.gzkit/skills/` and
`.gzkit/agents/`. Records that name the model which did a piece of work
(the ledger, handoffs, provenance fields in `data/`, the card registry in
`data/frontier_model_cards.json`) are outside the scope and stay exact.

#### What fails closed

| Shape | Example |
|-------|---------|
| Family, then version | `claude-opus-5-5`, `claude-haiku-4-5-20251001` |
| Version, then family | `claude-3-5-sonnet` |

Not flagged: a class name, a placeholder with no version digit
(`claude-<tier>-<n>`), and `claude-` names that carry no version
(`claude-code`).

#### Exit codes

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Canon names every model by class | — |
| 1 | A canon file carries a versioned model ID | Replace the ID with its class, then re-run `uv run gz validate --model-class-only` |

Measured, not transcribed: a planted `claude-haiku-4-5` in a temporary
project's `.gzkit/rules/` exits **1** with `path:line` attribution. Under an
open Maintenance Hangar the finding is reported advisory and the run exits 0.

#### Examples

```bash
# Scope a run to this check alone
uv run gz validate --model-class-only

# Machine-readable output
uv run gz validate --model-class-only --json
```

Rule home: `.gzkit/rules/model-selection.md` § Skill frontmatter.

### `--size-limit-citations`

Fails closed when a live surface states a function or module size limit as a
number instead of citing the threshold table (GHI #1366; a `gz validate` scope
since GHI #1370, widened by GHI #1367). Runs in the **default** `gz check`
scope, so the flag is for scoping a single run.

Function and module size are the `lizard_nloc` and `lizard_file_nloc` bands of
`.gzkit/rules/complexity-thresholds.json`. When the table moved off the old
numbers, skills, a persona and docstrings kept restating them as the rule, and
nothing noticed.

**Scope** — Markdown and JSONL under `.gzkit/skills/`, `.gzkit/rules/`,
`.gzkit/personas/`, `.gzkit/agents/`, `.gzkit/templates/`, `.gzkit/chores/`,
`.gzkit/corpus/`, `docs/user/` and `docs/governance/`, plus `AGENTS.md`,
`CLAUDE.md` and `README.md`; and the strings and comments of Python under
`src/gzkit/`. Each file is read sentence by sentence with whitespace collapsed, so a
phrase wrapped across lines is still seen; underscore emphasis is dropped and a code
span is also read alone. Not read: the threshold authority, dated records (a path
part carrying an ISO date, the `harbor-` records, `rule-version-history.md` and the
"Not canon" alignment map), chore proofs and archives, and the pool ADRs, which drain
into the requirements catalog (operator ruling on #1367). Class size is out of scope,
because `pythonic.md` owns that limit. A root absent from gzkit's own tree is a
finding, so a renamed directory cannot shrink the fence; in an adopter project an
absent root is skipped.

**Dated history** passes only when its sentence carries an anchored form: "then in
force", "then in" a path to `pythonic.md`, "at the time" closing a parenthesis,
"until" a commit hash, or an ISO date followed by "census". A bare "then" is not
history.

#### What fails closed

The test is proximity inside one clause, not a list of phrasings: a list kept
missing natural wordings (#1367 review).

| Shape | Example |
|-------|---------|
| A function, method, module or file, then a number and a line unit within sixty characters | "keep functions to *N* lines", "the module size limit is *N* lines", "*N* lines of code", "no file should exceed *N* lines" |
| A number and a line unit, then a function, method or module within twenty characters | "the *N*-line module cap", "a *N* LOC module", "*N* lines per function" |
| One of them or a file, directly followed by a symbol and a number | "functions >*N* get split", "file length ≤ *N*" |
| One of them or a file, directly followed by a comparison word and a number | "files over *N* lines", "modules >*N*, functions >*M*" |

Numbers count as digits (with "k" or "+") or spelled out ("fifteen", "forty-five",
"a thousand"). A file is not a subject after a number, as a path part, or as an
instruction, rule or skill file. Not a limit: a subject naming what code prints
("module output") or a unit counting it ("*N* lines of log output"); a size attached
to "this", "that", "these", "those", "its" or "their" ("this 87-line function"),
unless a comparison or limit word makes it a bound (a separate limit in the same
sentence is still refused); a change's size counted in files
("*N* lines across *M* files"). A demonstrative before the subject exempts nothing. A general measurement ("the module is about *N*
lines") is refused like a limit: cite its source or date it. A subject and size
further apart than the windows, or split across table cells, pass.

#### Exit codes

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | No surface restates a size limit | — |
| 1 | A surface states a size limit as a number | Cite the `lizard_nloc` / `lizard_file_nloc` bands of the threshold table (or, in a dated record, anchor the history), then re-run `uv run gz validate --size-limit-citations` |

Measured, not transcribed: a planted module-size limit stated as a number, wrapped
across two lines, in a temporary project's `.gzkit/skills/` exits **1** with
`path:line` attribution (2026-11-28),
and the clean project exits **0**. Under an open Maintenance Hangar the finding
is reported advisory and the run exits 0.

#### Examples

```bash
# Scope a run to this check alone
uv run gz validate --size-limit-citations

# Machine-readable output
uv run gz validate --size-limit-citations --json
```

Rule home: `.gzkit/rules/pythonic.md` § Size Limits.

### `--dependency-currency-citations`

Fails closed when a live surface states a dependency age as a currency grade,
which only the dependency-currency chore may state (GHI #1368; a `gz validate`
scope since GHI #1370). Runs in the **default** `gz check` scope, so the flag
is for scoping a single run.

`.gzkit/chores/dependency-currency/CHORE.md` owns the grading. A skill once
restated a grade the chore never held, and nothing noticed.

**Scope** — `.md`, `.py`, `.json`, `.jsonl`, `.toml`, `.feature`, `.yaml` and
`.yml` files under `.gzkit/skills/`, `.gzkit/rules/`, `.gzkit/personas/`,
`.gzkit/agents/`, `.gzkit/templates/`, `.gzkit/chores/`, `.gzkit/corpus/`,
`docs/`, `src/gzkit/`, `data/`, `scripts/` and `features/`, plus the root
`AGENTS.md`, `CLAUDE.md` and `README.md`. Dated records are not read:
`docs/rnd/`, any `proofs/` or `archive/` directory. The chore itself is the
authority and must state its grade; a chore that states none is a finding. The
STDLIB-FIRST adoption signal ("five-year aging") carries no currency word and
passes, by operator ruling (2026-11-25). A root absent from gzkit's own tree is a
finding; in an adopter project it is skipped.

#### What fails closed

A clause naming a dependency (dependency, package, pin, release, analyzer, tool,
version, upstream), an age (a number of years, months, weeks or days) and a
currency word (stale, outdated, behind, old, ago, abandoned, not updated). Each
block is read whole with its whitespace collapsed, so a wrapped phrase is seen;
a grade split across clauses by a comma is a known limit.

#### Exit codes

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | No surface restates a currency grade | — |
| 1 | A surface states a dependency age as a grade, or the chore states none | Cite the chore instead of the age (or restore the chore's grade line), then re-run `uv run gz validate --dependency-currency-citations` |

Measured, not transcribed: a planted grade in a temporary project's `docs/`
exits **1**, and the clean project exits **0**. Under an open Maintenance Hangar
the finding is reported advisory and the run exits 0.

#### Examples

```bash
uv run gz validate --dependency-currency-citations
uv run gz validate --dependency-currency-citations --json
```

Rule home: `.gzkit/chores/dependency-currency/CHORE.md`.

### `--tidy-verdict-citations`

Fails closed when a live sentence says `gz tidy`'s exit status ignores its
findings (GHI #1373; a `gz validate` scope since GHI #1370). Runs in the
**default** `gz check` scope, so the flag is for scoping a single run.

Since GHI #1124, `gz tidy` exits 3 when a breach section has a finding and 0
only when none has. The fix left two rows in the gz-tidy skill stating the old
behavior as the corrective reality, and nothing noticed.

**Scope** — the same roots, root files and suffixes as
`--dependency-currency-citations`. Dated records are not read: `docs/rnd/`,
`docs/releases/`, any `proofs/` or `archive/` directory. A root, or either
dated-record directory, absent from gzkit's own tree is a finding, as the old
fence's root check required; in an adopter project it is skipped.

#### What fails closed

Within a sentence that names tidy, narrowed by operator ruling (2026-11-26) to
the shapes it judges reliably:

- a zero exit paired with "whatever", "regardless", "no matter" or "always";
- a zero exit "with", "when", "on", "despite" or "if" findings or breaches;
- findings or breaches, then "but", "yet" or "still" just before a zero exit;
- an exit code or status said to mean nothing, or to be ignored or distrusted.

A clause stating the contract with "only when" or "only if" is admitted. Not
judged: wording without a literal 0, and a claim whose "tidy" sits in an
earlier sentence. The full list of known gaps is recorded on GHI #1370.

#### Exit codes

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | No live sentence misstates tidy's verdict | — |
| 1 | A sentence says tidy's exit status ignores its findings | State the contract (exit 3 on a breach, 0 only when none has a finding), then re-run `uv run gz validate --tidy-verdict-citations` |

Measured, not transcribed: a planted stale claim in a temporary project's
`docs/` exits **1**, and the clean project exits **0**. Under an open
Maintenance Hangar the finding is reported advisory and the run exits 0.

#### Examples

```bash
uv run gz validate --tidy-verdict-citations
uv run gz validate --tidy-verdict-citations --json
```

Rule home: `.gzkit/skills/gz-tidy/SKILL.md` § Overview.

### `--moved-fact-citations`

Fails closed when a live sentence restates one of two facts the 2026-09-17
rewrite of root `AGENTS.md` moved or dropped (GHI #1374; a `gz validate` scope
since GHI #1370). Runs in the **default** `gz check` scope, so the flag is for
scoping a single run.

The rewrite moved the canonical receipt invocations into the `gz-arb` skill,
and by operator ruling dropped the count of recent `fix()` commits from
defect-fix routing as a criterion. Consumers kept restating both.

**Scope** — `.md`, `.py`, `.json`, `.toml`, `.yaml` and `.yml` files under
`.gzkit/skills/`, `.gzkit/rules/`, `.gzkit/templates/`, `.gzkit/agents/`,
`.gzkit/personas/`, `src/gzkit/` and `docs/user/`, plus the root `AGENTS.md`,
`CLAUDE.md` and `README.md`, skipping any `proofs/` or `archive/` directory.
`docs/governance/` is not read: it mixes live doctrine with dated records, so
the consumers repaired there are held by review only. A sentence carrying an ISO
date is a dated record and is admitted. A root absent from gzkit's own tree is a
finding; in an adopter project it is skipped.

#### What fails closed

A sentence (split at sentence ends, blank lines and the start of a list item or
table row) that names the dropped routing criterion with its commit-count
threshold or day window, or that places the moved invocations or the em-dash
pattern in the attestation section without naming `gz-arb`. A restatement in
other words, or one split across sentences, is not judged.

#### Exit codes

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | No live sentence restates a moved or dropped fact | — |
| 1 | A sentence restates one | Point at `gz-arb` or the routing facts instead, then re-run `uv run gz validate --moved-fact-citations` |

Measured, not transcribed: a planted restatement of the dropped criterion in a
temporary project's `docs/user/` exits **1**, and the clean project exits **0**.
Under an open Maintenance Hangar the finding is reported advisory and the run
exits 0.

#### Examples

```bash
uv run gz validate --moved-fact-citations
uv run gz validate --moved-fact-citations --json
```

Rule home: `docs/governance/defect-fix-routing.md` and the `gz-arb` skill.

### `--agents-md-numbering-citations`

Fails closed when a live surface cites root `AGENTS.md` by numbering its
2026-09-17 rewrite dropped (GHI #1375; a `gz validate` scope since GHI #1370).
Runs in the **default** `gz check` scope, so the flag is for scoping a single
run.

The rewrite rendered § Behavior Rules, § OPERATOR ECONOMY OF EFFORT and the
anti-vibing claims as unnumbered bullets and kept only three tags on DO IT
RIGHT. A numbered citation of any other points at nothing; cite the section
and quote the rule (`.gzkit/rules/skill-authoring.md` § Parsimony 2).

**Scope** — `.md`, `.py`, `.json`, `.toml`, `.yaml` and `.yml` files under
`.gzkit/skills/`, `.gzkit/rules/`, `.gzkit/agents/`, `.gzkit/personas/`,
`.gzkit/chores/`, `src/gzkit/` and `docs/user/`, plus the root `AGENTS.md`,
`CLAUDE.md`, `README.md` and `.gitattributes`. Skipped: any `proofs/`,
`archive/` or `templates/` directory (the adopter template keeps its own
numbering), `src/gzkit/handoff_api.py` by name (its parser names the old form
the handoff corpus still holds), and `docs/governance/`, which mixes live
doctrine with dated records. A piece carrying a date is a dated record and is
admitted. A root absent from gzkit's own tree is a finding; in an adopter
project it is skipped.

#### What fails closed

A piece (split at sentence ends, blank lines and the start of a list item or
table row) holding one of five shapes: a numbered Behavior Rule; a numbered
Always or Never heading, unless the piece names `behavior-rules.md`, which keeps
its own; a numbered Operator Economy item; a numbered operative claim; or a
dropped DO IT RIGHT tag in a piece naming DO IT RIGHT. The exact patterns and
examples are in `tests/governance/test_audit_agents_md_numbering_citations.py`.

#### Exit codes

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | No live surface cites dropped numbering | — |
| 1 | A piece cites a dropped number | Cite the section and quote the rule, then re-run `uv run gz validate --agents-md-numbering-citations` |

Measured, not transcribed: a planted numbered Behavior Rule citation in a
temporary project's `docs/user/` exits **1**, and the clean project exits
**0**. Under an open Maintenance Hangar the finding is reported advisory and
the run exits 0.

#### Examples

```bash
uv run gz validate --agents-md-numbering-citations
uv run gz validate --agents-md-numbering-citations --json
```

Rule home: `.gzkit/rules/skill-authoring.md` § Parsimony 2.

### `--campaign-credit-citations`

Fails closed when a live surface credits root `AGENTS.md` with naming or ruling
the active campaign (GHI #1376; a `gz validate` scope since GHI #1370). Runs in
the **default** `gz check` scope, so the flag is for scoping a single run.

The 2026-09-17 rewrite moved the campaign doctrine out of root `AGENTS.md`;
campaign work selection is carried by `gz-obpi-pipeline`. A skill and a
governance doc went on crediting the root contract with it.

**Scope** — `.md`, `.py`, `.json`, `.toml`, `.yaml` and `.yml` files under
`.gzkit/skills/`, `.gzkit/rules/`, `.gzkit/templates/`, `.gzkit/agents/`,
`.gzkit/personas/`, `.gzkit/chores/`, `src/gzkit/`, `scripts/`, `data/`,
`docs/user/` and `docs/governance/`, plus the root `AGENTS.md`, `CLAUDE.md` and
`README.md`. Skipped: any `proofs/` or `archive/` directory, any path whose
directory or file name holds an ISO date (dated plans, audits and snapshots),
and `docs/governance/rule-version-history.md`. A piece carrying an ISO date is a
dated record and is admitted. A root absent from gzkit's own tree is a finding;
in an adopter project it is skipped.

#### What fails closed

A piece (split at sentence ends, blank lines and the start of a list item or
table row) that names the campaign, or quotes the phrase by which its plan was
said to govern each session, together with the root contract's file name or
the title of its doctrine section. The exact patterns and examples are in
`tests/governance/test_audit_campaign_credit_citations.py`. A negation is
refused like a credit, and a credit in other words is not judged.

#### Exit codes

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | No live surface credits the root contract with the campaign | — |
| 1 | A piece credits it | Cite `gz-obpi-pipeline` or the campaign plan instead, then re-run `uv run gz validate --campaign-credit-citations` |

Measured, not transcribed: a planted credit in a temporary project's
`docs/user/` exits **1**, and the clean project exits **0**. Under an open
Maintenance Hangar the finding is reported advisory and the run exits 0.

#### Examples

```bash
uv run gz validate --campaign-credit-citations
uv run gz validate --campaign-credit-citations --json
```

Rule home: `gz-obpi-pipeline` (campaign work selection).

### `--harness-session-single-source`

Fails closed when gzkit's own source holds a quoted harness identity or session
variable outside `gzkit.lock_manager`, the one place they are read (GHI #1360; a
`gz validate` scope since GHI #1370). Runs in the **default** `gz check` scope,
so the flag is for scoping a single run.

GHI #484 corrected Claude Code's session variable in `lock_manager` while three
hooks kept their own copy of the read, with the wrong variable, so every row
they wrote carried no session. A second copy is the failure, so the scope
refuses one.

**Scope** — gzkit's own tree only: Python and Jinja templates under
`src/gzkit/`, Python under `scripts/`, `.gzkit/skills/`, `.gzkit/chores/` and
`.claude/hooks/`, and every file under `.gzkit/hooks/` (the extensionless git
hooks), skipping Markdown and `__pycache__`. `src/gzkit/lock_manager.py` and the
scope's own module, which must name what it refuses, are the homes. In an
adopter project the scope reads nothing: its code may read the harness
variables however it likes. A root or home absent from gzkit's tree is a
finding.

#### What fails closed

A line holding a quoted name of a harness identity or session variable, in any
read form (`getenv`, a wrapped `environ.get`, `in`, `setdefault`, `pop`, an
alias, a rendered template string). A name assembled at run time is not caught.

#### Exit codes

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | The harness variables are read only in their home | — |
| 1 | A file holds a quoted harness variable outside it | Read them through `gzkit.lock_manager` (`resolve_agent`, `harness_session_id`), then re-run `uv run gz validate --harness-session-single-source` |

Measured, not transcribed: in a temporary gzkit-shaped tree, a planted read in
`scripts/` exits **1** and the clean tree exits **0**; the same read in an
adopter-shaped tree exits **0**. Under an open Maintenance Hangar the finding is
reported advisory and the run exits 0.

#### Examples

```bash
uv run gz validate --harness-session-single-source
uv run gz validate --harness-session-single-source --json
```

Rule home: `src/gzkit/lock_manager.py` (`resolve_agent`, `harness_session_id`).

### `--related-skill-citations`

Fails closed when a skill's `## Related Skills` section names a skill that is
not live, or holds a line the scope cannot read (GHI #1381; a `gz validate`
scope since GHI #1370). Runs in the **default** `gz check` scope, so the flag
is for scoping a single run.

The `lint`, `test` and `format` skills were retired into `gz-check`, yet
`git-sync` kept listing all three, in canon and in the template `gz init`
delivers. Nothing resolved a related-skill name, so a retirement left its
consumers pointing at nothing.

**Scope** — the `## Related Skills` section (any letter case) of every
`SKILL.md` under `.gzkit/skills/` and `src/gzkit/templates/skills/`. A name is
live when `gz skill list` would list it: a skill directory under the configured
skills path whose `lifecycle_state` is not `retired`. The vendor mirrors and
`src/gzkit/skills/` copy canon and are not read again. A root absent from
gzkit's own tree is a finding; in an adopter project it is skipped.

#### What fails closed

- A skill-shaped name (opening a `-` or `*` list item, or in a table row's
  first cell, where `/` may join several) that is not a live skill.
- Any other non-blank line in the section, apart from a table's header row and
  separator: an entry shape the scope does not know fails rather than passing
  unchecked.

#### Exit codes

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Every Related Skills entry names a live skill | — |
| 1 | An entry names no live skill, or a line cannot be read | Name the live successor, or reshape the line as a list item or table row, then re-run `uv run gz validate --related-skill-citations` |

Measured, not transcribed: a planted entry naming an absent skill in a temporary
project exits **1**, and the same project naming a live skill exits **0**. Under
an open Maintenance Hangar the finding is reported advisory and the run exits 0.

#### Examples

```bash
uv run gz validate --related-skill-citations
uv run gz validate --related-skill-citations --json
```

Rule home: `.gzkit/rules/skill-authoring.md`.

### `--canon-relative-links`

Fails closed when a relative link in a canonical skill, rule, chore, persona or
agent file does not resolve from the linking file's directory (GHI #1379; a
`gz validate` scope since GHI #1370). Runs in the **default** `gz check` scope,
so the flag is for scoping a single run.

Three skill links were written one level short (`../../docs/…` from
`.gzkit/skills/<name>/SKILL.md`, which lands in `.gzkit/`), and nothing
resolved skill links: the pointer-integrity check reads blockquote pointers
only, and the docs build does not build skills.

**Scope** — gzkit's own tree only: every `.md` file under `.gzkit/skills/`,
`.gzkit/rules/`, `.gzkit/chores/`, `.gzkit/personas/` and `.gzkit/agents/`,
skipping any `proofs/` or `archive/` directory and every generated `AGENTS.md`
(tracked under #1380). In an adopter project the scope reads nothing: delivered
canon links to `docs/` paths an adopter never has, which is #1138's defect. A
root absent from gzkit's tree is a finding.

#### What fails closed

An inline `[text](target)` outside fenced code and inline code spans, whose
target has no URL scheme and does not start with `#` or `<`, and whose path
(before any `#`) does not exist relative to the linking file. Anchors, titled
links, angle-bracket targets, reference-style links and HTML links are not
checked.

#### Exit codes

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Every relative link in canon resolves | — |
| 1 | A link does not resolve | Correct the path (from `.gzkit/skills/<name>/` the repo root is `../../../`), then re-run `uv run gz validate --canon-relative-links` |

Measured, not transcribed: in a temporary gzkit-shaped tree, a link one level
short exits **1** and the corrected link exits **0**; the short link in an
adopter-shaped tree exits **0**. Under an open Maintenance Hangar the finding is
reported advisory and the run exits 0.

#### Examples

```bash
uv run gz validate --canon-relative-links
uv run gz validate --canon-relative-links --json
```

Rule home: `.gzkit/rules/skill-authoring.md`.

### `--mode-contract-accepted`

Fails closed when an Accepted cell of RP-12's § Mode Contract
(`docs/governance/harbor-ro12-contractor-kit.md`) is not the one its row's red
point derives from the ledger (RP-12 ruling 275). Runs in the **default**
`gz check` scope and as its own step, *Mode Contract accepted*, pinned at
CRITICAL: a kit control is on out of service too (ruling 28), so an open
Maintenance Hangar never demotes it.

A control restored under a repair order counts as accepted only through its
red-witness (I) review (ruling 18). Each row names the red point that accepts
it, `<order-id>/red/<kind>:<name>` on the dock-trial order once that order is
opened, and `none` before; the Accepted column is then derived, never typed.
`data/dock_trial_order.json` names the dock-trial order, `null` until the commit
that opens it writes its id (ruling 276).

**Scope** — gzkit's own tree only: the § Mode Contract table of the RP-12 page,
read against `.gzkit/ledger.jsonl` and `data/dock_trial_order.json`. In an
adopter project the scope reads nothing. In gzkit's tree a missing page,
section, table or column, or a missing dock-trial record, is a finding.

#### What fails closed

- A row whose Accepted cell starts `accepted` while its red point is unsigned,
  or names `none`: a hand-typed accepted.
- A row whose Accepted cell starts `not yet` while an accepted (I) review with
  no finding signs its red point.
- A cell starting with neither `accepted` nor `not yet`.
- A Red point cell that is neither `none` nor a red point
  `<order-id>/red/<kind>:<name>`.
- A red point named while `data/dock_trial_order.json` names no opened
  dock-trial order, or a red point on any other order.
- A `data/dock_trial_order.json` that is not an `_doc` and an `order` id or
  `null`, or that names an order the ledger has not opened.
- A table without its `Red point` or `Accepted` column, or naming either twice, or a
  row with fewer or more cells than its header.
- A page holding a second `## Mode Contract` section.
- A header without its delimiter row or with one of another width, a table
  holding no row, and a line that
  reads as a table row below a blank line after the table, so no row hides from
  the read.

The table is read as GitHub-flavoured Markdown reads one: a row's outer pipes
are optional, so a row written without a leading pipe is judged like any other.

A point is signed as `gz wp inspect` and its import book it: an
`acceptance_recorded` review row on the point's order, its check tier
`inspection`, whose one review is an accepted inspection with no finding.

#### Exit codes

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Every Accepted cell is the one its red point derives | — |
| 1 | A cell disagrees, or the table cannot be read | Write the derived cell (`accepted` only once the row's red point is signed, `not yet` otherwise), then re-run `uv run gz validate --mode-contract-accepted` |
| 1 | A point is off the dock-trial order, or the dock-trial record is refused | Name `none` until `data/dock_trial_order.json` names the opened dock-trial order, written in the commit that opens it, then re-run `uv run gz validate --mode-contract-accepted` |

Measured, not transcribed: on the live page every row names `none` and reads
`not yet`, and the scope exits **0**; the `mode-contract-accepted` negative
control plants a hand-typed accepted, an accepted on an unsigned point, a
point outside the grammar, a point on another order than the dock-trial order,
a hand-typed accepted without outer pipes and `not yet` on a signed point, and
the scope refuses each, while `accepted` on a signed point stays silent. A hand-typed `accepted`
on a live row exits **1** with the hangar open: the scope is not demoted.

#### Examples

```bash
uv run gz validate --mode-contract-accepted
uv run gz validate --mode-contract-accepted --json
```

Rule home: `.gzkit/rules/mode-contract.md`; ruling 275 in
`docs/governance/harbor-ro12-contractor-kit.md`.

### `--hexagon-dependencies`

Holds the package to the hexagon's dependency rules, read from the
hexagonal architecture system package map in `pyproject.toml`
`[tool.py-gzkit.hexagon]` (RP-15 tranche 6). Runs in the **default**
`gz check` scope, so the flag is for scoping a single run.

The kernel's dependency checker (`gzkit.kernel.dependency_checker`) parses
every module of the mapped package, in every subdirectory, without importing it,
and judges each module's own imports (function-local and `TYPE_CHECKING` ones
included); it does not follow an import chain to further modules. It
reports four kinds of finding, each against
`docs/governance/hexagonal-architecture.md` § The dependency rules:

| Finding | Meaning |
|---------|---------|
| `unmapped` | A package or module no region of the map names |
| `import` | An import the importer's region may not make: a region outside its row, another adapter, or a library other than Pydantic inside the walls |
| `base` | A kernel base (`ValueObject`, `Entity`, `DomainEvent`, `Command`, `Query`, `Dto`) subclassed outside its region, directly or through another class of the package |
| `handler` | A handler that does not inherit exactly one use-case `Protocol` from the driving ports, or does not take its name from it |

gzkit's code migrates into the regions only after return to service, so
today's findings are held in the shrink-only
`data/hexagon_dependency_baseline.json`, a registered shrink-ratchet. A finding
the baseline does not hold fails, and so does a held finding the tree no longer
produces: the list only shrinks. An unmapped finding names the module's highest
unmapped ancestor and its imports are not judged, so code added inside an
already-held package adds no finding. A project with no package map passes; a
malformed map, a map whose package is not under its source root, and a
baseline that is not an object of finding keys each fail.

#### Exit codes

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | No finding outside the baseline, and none left in it that the tree no longer produces | — |
| 3 | A new finding, a repaired finding still in the baseline, a malformed package map or baseline, or a package not on disk | Move the code where the map places it or drop the import; remove a repaired entry from the baseline; then re-run `uv run gz validate --hexagon-dependencies` |

Measured, not transcribed: a temporary project mapping `app.core.domain` and
`app.cli`, with `app/core/domain/record.py` importing `app.cli`, exits **3**
with the finding `import app.core.domain.record -> app.cli`. Under an open
Maintenance Hangar the finding is reported advisory and the run exits 0.

#### Examples

```bash
# Scope a run to this check alone
uv run gz validate --hexagon-dependencies

# Machine-readable output
uv run gz validate --hexagon-dependencies --json
```

Rule home: `.gzkit/rules/hexagonal-architecture.md` rule 7.

### `--hexagon-tests`

Holds every test module that covers a hexagon region to `.gzkit/rules/tests.md`
§ Hexagon tests (RP-7, change order of 2026-11-12). Runs in the **default**
`gz check` scope, so the flag is for scoping a single run.

A test module covers a region when it imports, at any depth of the file, a
module that the package map in `pyproject.toml` `[tool.py-gzkit.hexagon]` places
in the domain, either port package, the handlers or an adapter region. The
kernel and the configurator are not held. Three gates run over each held module:

| Finding | Gate | Meaning |
|---------|------|---------|
| `mock` | fakes only (#91) | A test covering an inner region imports `unittest.mock`; or a test covering only adapters patches a target inside the package, or builds a bare `Mock()`, `MagicMock()` or another double, which nothing shows stands at the outer edge |
| `labels` | given, when, then (#91a) | A test method lacks `# given`, `# when` and `# then` comments in that order, read with `tokenize` |
| `covers` | names its REQ (#91b) | A test method carries no `@covers`; a module declaring `# hexagon-test: fake-adapter` is exempt |

The variant gate (#91c) is due by the first hexagon REQ admitted, and is not
part of this scope.

What the scope reads, and what it does not:

- Coverage is judged from import statements, at any depth of the file. A module
  reached only as an attribute of `import gzkit`, through `importlib`, through a
  helper module, or by running the CLI in a subprocess does not mark a test as
  covering its region.
- Inside the walls, any reach into `unittest.mock` is a finding: an import of it,
  or an attribute path such as `unittest.mock.patch` after `import unittest`.
- In an adapter test, a patch target is read by position or by keyword
  (`target=`, `attribute=`, `in_dict=`). A string naming a module inside the
  package is a finding even when the attribute it replaces is a library's, as in
  `"gzkit.cli.main.subprocess.run"`: the gate judges a string target by its prefix,
  so patch the library itself (`"subprocess.run"`) instead.
  The doubles are `Mock`, `MagicMock`, `AsyncMock`, `NonCallableMock`,
  `NonCallableMagicMock`, `PropertyMock`, `ThreadingMock`, `create_autospec` and
  `mock_open`, and a class built on one of them.
- A test module that is not UTF-8 or does not parse fails the scope.

Today's findings are held in the shrink-only `data/hexagon_test_baseline.json`,
a registered shrink-ratchet. A finding the baseline does not hold fails, and so
does a held finding the tree no longer produces, so the list only shrinks. A
project with no package map passes. A malformed map, a test module that does not
parse, and an unreadable baseline each fail.

#### Exit codes

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | No finding outside the baseline, and none left in it that the tree no longer produces | — |
| 3 | A new finding, a repaired finding still in the baseline, a test module that does not parse, or a malformed map or baseline | Rewrite the test with fakes, labels and `@covers`; remove a repaired entry from the baseline; then re-run |

Measured, not transcribed: a temporary project mapping `app.core.domain` and
`app.cli`, whose `tests/test_run.py` calls `app.cli.main.run` with no labels and
no `@covers`, exits **3** with two findings:

```text
❌ Validation failed with 2 error(s):

   → [hexagon_tests] tests/test_run.py
    covers tests/test_run.py::TestRun.test_run: a new hexagon test finding
(.gzkit/rules/tests.md § Hexagon tests). ...

   → [hexagon_tests] tests/test_run.py
    labels tests/test_run.py::TestRun.test_run: a new hexagon test finding
(.gzkit/rules/tests.md § Hexagon tests). ...
```

Under an open Maintenance Hangar the findings are reported advisory and the run
exits 0.

#### Examples

```bash
# Scope a run to this check alone
uv run gz validate --hexagon-tests

# Machine-readable output
uv run gz validate --hexagon-tests --json
```

Rule home: `.gzkit/rules/tests.md` § Hexagon tests.

### `--changelog`

Hermetic structural audit of `CHANGELOG.md` (GHI #685). Verifies the changelog
conforms to `.gzkit/templates/changelog.md`: version headers are `## [Unreleased]`
or `## vX.Y.Z (YYYY-MM-DD)` (Semantic Versioning + ISO date), section headings are
drawn from the closed Good-Docs category set (Release highlights, Added, Changed,
Deprecated, Fixed, Security, Breaking changes), and every entry cites `GHI #N`
(Release highlights are prose summaries and are exempt).

The check is **offline and deterministic** by contract. The complementary
*coverage* half — that every closed-since-tag GHI actually appears — is networked
and lives in the `gz-patch-release` ceremony, not this scope (hermeticity split;
see `.gzkit/rules/changelog-release-notes.md` § Enforcement). It runs standalone
and at release-time; it is **not** part of the default `gz check`.

#### Exit codes

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | `CHANGELOG.md` conforms | — |
| 1 | One or more structural violations (bad version header, disallowed category, or an entry missing its `GHI #N` citation) | Fix the flagged line(s) to match `.gzkit/templates/changelog.md` |

#### Examples

```bash
# Run the changelog structural audit
uv run gz validate --changelog
```

Clean state:

```
$ uv run gz validate --distribution
Validated: distribution

✓ All validations passed (1 scope).
$ echo $?
0
```

Drift detected (ON_DISK_NOT_BASELINE):

```
$ uv run gz validate --distribution
Validated: distribution

❌ Validation failed with 1 error(s):

   → [distribution] src/gzkit/skills/new-skill/SKILL.md
    ON_DISK_NOT_BASELINE: 'src/gzkit/skills/new-skill/SKILL.md' exists on disk
    and is covered by a wheel include glob but is NOT in the baseline manifest.
    Resolution: add to data/distribution_baseline_manifest.json.
$ echo $?
3
```

Malformed `pyproject.toml` (system error):

```
$ uv run gz validate --distribution
distribution-audit: cannot parse pyproject.toml: ...
$ echo $?
2
```

### `--regenerate`

Rewrite `data/distribution_baseline_manifest.json` from on-disk canonical surface
truth. Always combine with `--distribution`.

The regenerator is the canonical one-command recovery for `ON_DISK_NOT_BASELINE`
drift — new canonical surface files added after the baseline was frozen.
Symmetric to `gz register-adrs` for the ADR status index (per
`AGENTS.md` § Governance doctrine surfaces, ADR status index regeneration).

The regenerator:
1. Walks each surface root tracked by the manifest (`src/gzkit/skills/`, `rules/`, etc.)
2. Applies per-surface classifiers to skip `package_only` and `runtime_state` files
3. Writes the new manifest atomically via temp-file-and-rename
4. Appends a `distribution_baseline_regenerated` ledger event capturing hash before/after

After regeneration, `gz validate --distribution` should exit 0 on a clean tree.

#### Exit codes

| Code | Meaning |
|------|---------|
| 0 | Regeneration completed; `data/distribution_baseline_manifest.json` updated |
| 2 | System/IO error reading `pyproject.toml` or the manifest |

#### Examples

```bash
# Before: validate fails with ON_DISK_NOT_BASELINE errors
uv run gz validate --distribution

# Fix: regenerate the baseline from on-disk truth
uv run gz validate --distribution --regenerate

# After: validate exits 0 on a clean tree
uv run gz validate --distribution
```

### Stale lifecycle pointers (second arm of `--cli-alignment`)

Fails closed when a canonical skill or rule asserts a **pending lifecycle step**
for an ADR whose status is terminal (GHI #846). This has no flag of its own — it
runs as the second arm of `--cli-alignment`, because a doc naming a verb that does
not resolve and a skill claiming a pending step from a terminal ADR are the same
class of unresolvable pointer.

A cross-artifact reference can name its target's *identity* or its target's
*status*. Identity references survive the target's lifecycle; status references
silently invert when it moves, and nothing re-reads them. Measured 2026-08-21:
four skills told every agent that read them that a pool ADR was "awaiting
promotion" and that "the pool ADR's promotion will bind T2 receipts". That ADR
had been `status: Superseded` since 2026-05 — there was no promotion pending and
none could ever occur.

This is the ADR/OBPI-status member of the family `--cli-alignment` already
covers for CLI verbs: a reference pointing at something that cannot resolve is
the same class of defect as an unresolvable import.

### `--how-coverage`

Fails closed when the `gz-how` flow guide falls behind the skill catalog
(GHI #1106). Runs in the **default** tier. Four checks, each against the
project's own `.gzkit/skills/`:

- every live skill has a row in the hub's catalog under a flow, or a line in its
  "Not in the catalog" list with a reason;
- every skill the hub or a flow file names exists and is not retired;
- every `references/*.md` link in the hub resolves;
- every flow file under `references/` is linked from the hub.

A catalog row or exclusion that does not parse is itself a finding. A project
with no `gz-how` skill is skipped.

```bash
uv run gz validate --how-coverage
```

The router `gz-how` replaced carried the same duty in prose with no gate, and
fell 36 skills behind a 73-skill catalog.

### `--pending-renames`

Fails closed (exit 3) while the ledger holds events under a bare
`ADR-X.Y.Z` or `OBPI-X.Y.Z-NN` whose artifact's on-disk id is its slug and no
`artifact_renamed` event yet maps one to the other (GHI #1118). It runs the
same detector as `gz migrate-semver`, in the **default** tier, so the drift
fails the gate instead of waiting for an operator to remember the migration
(AGENTS.md § Architectural Boundaries 4). The finding lists every pending pair.

Repair: review with `uv run gz migrate-semver --dry-run`, then append the
renames with `uv run gz migrate-semver`. Producers record the slug id since
GHI #1118 (`gz adr evaluate`, `gz obpi lock`, the airlock), so new pending
renames come only from older history or an id no producer resolved.

```bash
uv run gz validate --pending-renames
```

### `--doc-code-citations`

Fails closed when prose under `docs/governance/**` cites a `src/gzkit/` module
that does not exist (GHI #1083). Runs in the **default** tier — no flag needed
for `gz check`; the flag scopes a run to this arm alone.

```bash
uv run gz validate --doc-code-citations
```

This is the governance-prose member of the family `audit_skill_code_citations`
covers for `.gzkit/skills/**` (GHI #896). That arm declined to widen its
population without measuring first; the measurement arrived and is why this one
exists. When it landed, `docs/governance/**` cited **123** distinct `src/gzkit/`
paths and six did not resolve — two of them, `src/gzkit/cli.py` and
`src/gzkit/governance/trust_audits.py`, paths GHI #896 had already repaired in
the skills population and left rotting in this one, with every gate green.

**Scope is the existence half only.** Whether a cited path resolves is
mechanical; whether a cited *line number* still holds drifts on every edit to
the cited file, and this arm does not claim it.

**Exempting a citation.** Governance prose legitimately cites a path that does
not resolve, in three measured shapes: a dated audit record citing a path that
was correct at its date, corrective prose quoting a superseded path beside its
replacement, and an unexecuted spec naming a module it proposes to build. Put
the marker on the line before the item:

<!-- gz-validate-skip: code-citation -->
```markdown
<!-- gz-validate-skip: code-citation -->
- As it stood in January: `src/gzkit/cli.py`
```

The marker exempts **one item** — a list item and its continuation lines, or a
paragraph — ending at the next blank line or the next list item. It does not
exempt the rest of a list, so a corrective entry in an amendment log does not
silently exempt its siblings. Citations inside fenced code blocks are not read.

- Scans `.gzkit/skills/*/SKILL.md` and `.gzkit/rules/*.md` (canonical only —
  generated mirrors carry the same text and are repaired by sync, so flagging
  them would report one defect five times).
- Judges line by line: a claim and a reference three paragraphs apart are not
  the same assertion.
- Terminal statuses: `Superseded`, `Withdrawn`, `Validated`, `Completed`,
  `Retired`. A `Pool` or `Draft` ADR genuinely awaiting promotion is exactly
  what the phrasing is for and passes.
- **Citing a terminal ADR stays legal.** Only claiming something is *pending*
  from it is refused — history references must remain writable.

```bash
gz validate --cli-alignment
```

Recovery: state what the artifact **is** and where its scope actually lives,
rather than what it is waiting to do.

### `--unscoped-rules`

Enforces the agent-rule placement invariant ([ADR-0.0.20](../../design/adr/foundation/ADR-0.0.20-agent-rule-placement-invariant/ADR-0.0.20-agent-rule-placement-invariant.md)). Non-path-scoped agent rules (`paths: "**"` or missing `paths:`) may not live under any vendor-surface rules directory — they belong in `AGENTS.md` (root or hierarchical per-directory) at the narrowest appropriate scope.

- Enumerates canonical `.gzkit/rules/*.md` files (mirrors under `.claude/rules/`, `.github/instructions/` etc. are not checked — the sync contract guarantees mirror fidelity).
- Parses YAML frontmatter and classifies each file as `concrete` (PASS), `missing-paths` (VIOLATION), or `universal-glob` (VIOLATION).
- Consults `.gzkit/manifest.json#/rules/unscoped_allowlist` for explicit exceptions.

```bash
# Check the canonical rule files
gz validate --unscoped-rules

# Machine-readable result (parseable via json.loads, roundtrips through UnscopedRulesResult)
gz validate --unscoped-rules --json

# List current allow-list entries and exit 0
gz validate --unscoped-rules --allowlist-only
```

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | All rule files PASS or ALLOWLISTED | — |
| 2 | I/O error — missing or malformed `.gzkit/manifest.json`, or unreadable rule file | Restore the manifest from git; fix the file referenced in the error |
| 3 | Policy breach — one or more non-allowlisted violations | Narrow the file's `paths:` to a concrete glob, fold the content into `AGENTS.md`, or add an explicit allow-list entry under `rules.unscoped_allowlist` in `.gzkit/manifest.json` (entry must include `file`, `rationale` ≥20 chars, `tracking_ref` matching `GHI-\d+` or `ADR-[\d.]+[-\w]*`, and ISO `added_date`) |

No `--fix` variant: recovery is a judgment call (narrow vs. fold vs. allow-list) and the wrong automatic choice is worse than a prompted fix.

Included in `gz validate --audits` and `gz check` aggregate passes — future unscoped rules cannot silently accrete.

### `--rule-version-markers`

Enforces the rule-version-marker invariant declared by [`.gzkit/rules/skill-surface-sync.md`](https://github.com/tvproductions/gzkit/blob/main/.gzkit/rules/skill-surface-sync.md) § Non-negotiable rules #2: every canonical rule under `.gzkit/rules/` carries a body-level `<!-- rule-version: X.Y.Z -->` comment **and** a visible `> **Rule version:** \`X.Y.Z\`` block quote naming the same version.

The clause was binding but unenforced. Four rules shipped with no marker at all, and three of those four (`adr-audit.md`, `cli.md`, `pythonic.md`) were among the worst-drifted files surfaced by the Pass A conflict-matrix re-run (2026-07-16) — a rule with no version marker has no staleness signal, so nothing prompts a re-read when the code it describes moves.

```bash
# Check the canonical rule surface (also runs inside `gz check`)
gz validate --rule-version-markers
```

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Every canonical rule carries an agreeing marker + block quote | — |
| 1 | One or more rules missing a marker, or marker/block quote naming different versions | Add or reconcile the marker per `skill-surface-sync.md` § Version discipline, then `uv run gz agent sync control-surfaces` |

`.gzkit/rules/AGENTS.md` is exempt — it is a generated concatenation, not an authored rule.

Runs in the default (no-flag) `gz validate` scope set and in `gz check`.

### `--doc-surface-parity`

Fail-closed if any `.md` file exists under `docs/user/commands/`.
That directory was decommissioned in favour of the canonical
`docs/user/manpages/` surface (GHI #418). Included in `--audits`
and `gz check`.

### `--absorption-duplicates`

Detects parallel OBPI evaluations of the same opsdev/airlineops source
module across different parent ADRs (GHI #376). Walks every OBPI brief
under `docs/design/adr/**/obpis/`, extracts the opsdev source path from
each brief's `## Source Material` block, and groups records by source
path. When the same source path appears in briefs under two or more
distinct parent ADRs, each unwaived brief is flagged.

A legitimate by-reference closure (e.g. ADR-0.26.0 confirming a module
ADR-0.25.0 already absorbed) opts out by declaring
`paired_with: <prior-brief-id>` in frontmatter. Either side of the pair
may carry the marker; pairing is mutual. A third brief arriving without
its own pairing fires the audit on itself alone — the prior pair is an
acknowledged closure, not a recurrence.

```bash
# Audit every brief tree against the duplicate-evaluation invariant
gz validate --absorption-duplicates

# Machine-readable per-brief records
gz validate --absorption-duplicates --json
```

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | No cross-ADR duplicates, or all duplicates have a `paired_with:` waiver | — |
| 3 | Same opsdev source path appears in OBPIs across distinct parent ADRs without a pairing | Add `paired_with: <prior-brief-id>` to the by-reference brief's frontmatter, or — if the second evaluation is genuinely independent — document the rationale and pair the briefs explicitly |

### `--orphaned-implementation`

Detects the silent broken state where a prior session claimed an OBPI
lock, made allowed-path edits, then force-released the lock without
running `gz obpi complete` (GHI #438). Walks every brief under
`docs/design/adr/**/obpis/`; for each whose frontmatter `status:` is
not `Completed`/`attested_completed`/`validated`/`Withdrawn`, the audit
inspects the brief's `## Allowed Paths` and the ledger:

1. Find the latest `obpi_lock_claimed` for this OBPI.
2. If any `obpi_completion_*` event exists at or after that claim, the
   brief is considered ceremonialized — skip.
3. Otherwise, look for an `obpi_lock_released` with `force: true` after
   the claim.
4. If a force-release exists, scan `artifact_edited` events between
   claim and release for paths covered by the brief's allowed-paths
   (literal, directory-prefix, or glob-root match).
5. If matches exist, the brief is fingerprinted as
   *implementation landed without ceremony*.

Opt-out marker (binding): an intentional implementation-without-ceremony
must place the line
`<!-- gz-validate-skip: orphaned-implementation GHI-<num> -->`
anywhere in the brief body and file a tracking GHI explaining why. The
marker shape follows the GHI #432 speculative-skip convention so both
validators share one opt-out vocabulary.

```bash
# Audit every non-completed brief against the ledger window
gz validate --orphaned-implementation

# Machine-readable per-brief records
gz validate --orphaned-implementation --json
```

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | No orphaned implementations, or all flagged briefs carry the skip marker | — |
| 3 | One or more non-completed briefs have lock-claim + force-release + allowed-path edits without `obpi_completion_*` | By case. Work still in flight (an abandon release or an ended session): the operator re-claims the lock with `uv run gz obpi lock claim <OBPI-ID>`; a claim later than the force-release clears the finding. Work ready for ceremony: run `uv run gz obpi pipeline <OBPI-ID> --from=verify`. Intentional without ceremony: file a tracking GHI and add the skip marker to the brief body |

Included in `gz validate --audits` and `gz check` aggregate passes.

### `--evaluation-justify-binding`

Enforces the ADR-0.0.26 evaluation feedback-loop doctrine (§ Decision #2). Reads the most
recent `adr-evaluation` ledger event for the specified artifact. With no ID it checks every
evaluated ADR whose lifecycle can still advance, once each under its current ID after renames;
a `Validated` or `Abandoned` ADR is skipped (GHI #1150). If any dimension score is below `low_score_threshold` **or** the number of
red-team challenges fired is at or above `red_team_count_threshold` (both configured in
`data/eval_feedback_thresholds.json`), a qualifying `gz-justify` walkthrough
must exist under `artifacts/justify/`. The gate is also called automatically before any artifact
advances past `Pending` lifecycle state.

A walkthrough qualifies only when **all** of these hold (GHI #996). A file merely present under
the subject's name, including an empty one, does not qualify:

1. It parses as a walkthrough, the same read `gz justify validate` performs.
2. Every section is filled. This is a structural check, not a judgment of reasoning quality.
3. Its own frontmatter names the evaluated subject. The filename carries no weight.
   - **ADR evaluation:** an OBPI under that ADR, or a draft slug of the ADR ID with dots as dashes.
     A short and a full ID of the same ADR both match, as does any earlier ID the ledger renamed
     to it, such as a feature ID before a pool demotion. A tracking-GHI walkthrough never does.
   - **OBPI evaluation:** that OBPI's own anchor.
4. It was generated at or after the evaluation it answers (the event's `timestamp`, else `ts`).

The finding names each walkthrough it refused and why.

```bash
# Check a specific artifact
gz validate --evaluation-justify-binding ADR-0.0.26

# Check every evaluated ADR that is not Validated or Abandoned
gz validate --evaluation-justify-binding
```

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | No violations — gate not triggered, or trigger + a qualifying walkthrough | — |
| 3 | Gate triggered (low score or high red-team count) with no qualifying walkthrough | For an ADR: `uv run gz justify OBPI-<X.Y.Z>-<NN> --save` for an OBPI under it, or `uv run gz justify --draft "<what the evaluation found>" --draft-slug adr-<x>-<y>-<z> --save`. For an OBPI: `uv run gz justify OBPI-<X.Y.Z>-<NN> --save`. Fill every section, confirm with `uv run gz justify validate <file>`, and commit it. `gz justify` refuses ADR anchors, so never `justify ADR-…` |

### `--intrinsic-attestation`

Validates every `intrinsic-complexity-attestation` event in the ledger against the canonical
schema (OBPI-0.0.29-07). Checks required string fields are non-empty, `crossing_band` is one
of `block`, `warn`, `advise`, and `crossing_value` is numeric. Returns no errors for a missing
ledger file (fail-open when attestation has never been used).

```bash
# Validate all intrinsic-complexity-attestation events in the ledger
gz validate --intrinsic-attestation
```

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | All events valid or no events present | — |
| 1 | One or more events have missing/invalid fields | Inspect the ledger event and re-run `gz complexity advise --attest-intrinsic` |

### `--advisor-proof-binding`

Defense-in-depth backstop for the verdict <-> proof binding (ADR-0.0.29 /
OBPI-0.0.29-08). Model-layer enforcement (OBPI-0.0.29-01: `Field(min_length=1)`
on `AdvisorDiagnosis.proof`) and engine-layer enforcement (OBPI-0.0.29-02:
`EngineError` raised before model instantiation when proof is unavailable)
prevent empty-proof diagnoses at runtime; this validator is the gate-time
defense against a future regression in either lower layer.

Three scan scopes:

1. **Fixture scope** — walks `tests/fixtures/advisor/*.json`, asserts each
   diagnosis fixture has non-empty `proof`. A speculative-marker escape
   (`"_negative_case": true` at the fixture's top level) skips fixtures
   explicitly authored as negative-case tests of the empty-proof rejection.
2. **Ledger scope** — reads `.gzkit/ledger.jsonl`, finds
   `intrinsic-complexity-attestation` events whose payload references a
   diagnosis id (via the OBPI-07 event shape), cross-checks that the cited
   diagnosis carries non-empty `proof`.
3. **Schema scope** — loads `src/gzkit/schemas/advisor_diagnosis.json` and
   asserts `properties.proof.minItems >= 1`.

```bash
# Run the binding audit; integrates with --all and gz check
gz validate --advisor-proof-binding
```

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | All scopes pass (vacuous when fixtures/ledger absent) | — |
| 1 | One or more diagnoses lack non-empty `proof` | Inspect named fixture/event/schema and restore the binding (or remove the empty-proof artifact) |

### `--lock-exchange-coupling`

Ledger-replay validator that fail-closes on any `obpi_lock_released` event
(post-OBPI-02 cutover) that violates the token-block discipline
(ADR-0.0.41 / OBPI-0.0.41-04). Enforced on the default `gz check` pipeline.

> **`--lock-handoff-coupling` is a deprecated alias** and still works (GHI #763).
> The register entry a token surrender cites is an **exchange record** under
> `.gzkit/locks/exchange/`, not a session handoff — the two are separate systems
> that shared a word. The ledger payload key stays `handoff_path`: the ledger is
> append-only and 204 historical events carry it, so the field name is part of
> the record. This validator resolves whatever path each event recorded, so
> pre-relocation events keep resolving under `.gzkit/handoffs/`.

Four failure conditions:

1. **Missing `handoff_path`** — the release event carries no register-entry
   reference; event timestamp, OBPI id, and agent are surfaced in the error.
2. **Nonexistent file** — `handoff_path` references a path absent on disk.
3. **Predated timestamp** — the handoff document's frontmatter `timestamp`
   predates the matching `obpi_lock_claimed` event for the same
   `(obpi_id, agent)` pair.
4. **Missing minimum-information field** — the handoff document is missing any
   of the four Sub-Invariant 2 fields: `last_lock_event_timestamp`,
   `last_commit_sha`, `branch`, or `## Decisions Made` body section.

Cutover detection: the `obpi_receipt_emitted` event for
`OBPI-0.0.41-02-claim-release-safety-primitives` in the ledger; events before
that timestamp are grandfathered. When no cutover event exists, all events
are grandfathered (validator exits 0).

```bash
# Run on the live ledger (clean ledger exits 0)
gz validate --lock-exchange-coupling
```

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | All post-cutover releases carry valid handoff_path and pass min-info checks | — |
| 3 | One or more releases violate the coupling invariant | Run `gz validate --lock-exchange-coupling` for diagnostic output; complete the OBPI with `gz obpi complete` (which writes the exchange record mechanically) or surrender with `gz obpi lock release --abandon <category>:<reason>` |

### `--qc-binding`

Behavioral QC-step binding audit (ADR-0.0.73 / OBPI-0.0.73-02). Flags any
bound QC step that passes its own negative-control fixture (a hollow step) or
exhibits one of the canonical theater signatures. The audit also classifies
advisory steps that self-register (e.g. `gz adr evaluate`), so a checker that
presents shape-graded scores as authoritative truth is a binding-mismatch
finding rather than a silent pass.

Detection is **behavioral**, not declarative: each `bound` step must fail its
registered negative control; a step that passes is theater regardless of its
docstring. Theater-signature detection is static, via the step's `theater_flags`
field; negative-control execution runs the step against a declared fixture.

The theater signatures (the first six calibrated on the ADR-0.0.37 facade; the
seventh on the GHI #624 evaluator defect, OBPI-0.0.73-07):

1. **mtime-where-name-says-content** — checks file mtime instead of content
2. **empty-input-passes** — always passes on empty or absent input
3. **copy-vs-self** — tautological fixture (fixture == expected)
4. **fixture-only** — runs only against its own fixture, never the real project
5. **skip-if-PASS** — short-circuits when a prior artifact is already PASS
6. **prose-graded-by-nothing** — emits prose never machine-verified
7. **shape-graded-not-substance** — renders an authoritative truth-score from
   prose shape or keyword presence rather than decision substance

Wired into the default `gz check` pipeline (fail-closed; exit 3 on findings).

```bash
uv run gz validate --qc-binding
uv run gz validate --qc-binding --json
```

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | No theater detected | — |
| 3 | Theater found — one or more bound steps exhibit a signature or pass their NC | Inspect findings; implement a genuine check that fails for the right reason; register an honest negative-control via `register_negative_control` (OBPI-06 fills in all existing steps) |

### `--fidelity-presence`

Fidelity-presence enforcement (ADR-0.0.73 / OBPI-0.0.73-08), mechanizing
Boundary Invariant #4: every non-pool ADR Decision must carry a parseable
`## Fidelity Assertions` block — runnable commands that exercise the ADR's
thesis against the real system. Without one, "VALIDATED = thesis exercised" is
false for that ADR (the block-less bypass the OBPI-04 adversarial audit
surfaced).

The scope walks every non-pool ADR Decision (`docs/design/adr/**/ADR-*.md`
whose stem matches its package directory; the `pool/` tree and
`ADR-CLOSEOUT-FORM.md` sidecars are excluded) and fails closed (exit 3) on any
whose block is absent, empty, or malformed. Pre-existing block-less ADRs are
enumerated in `data/fidelity_presence_grandfather.json` and pass — the
`sensitivity_floor_grandfather.json` cutover precedent: visible debt, fail-closed
on NEW ADRs only. A new block-less ADR (absent from the grandfather file) fails
closed; do **not** add new entries to silence a fresh violation. The ADR
template (`.gzkit/templates/adr.md`) seeds the stub so new ADRs carry the block
by construction.

Wired into the default `gz check` pipeline (fail-closed; exit 3 on findings).

```bash
uv run gz validate --fidelity-presence
uv run gz validate --fidelity-presence --json
```

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Every non-pool ADR Decision carries a block (or is grandfathered) | — |
| 3 | One or more non-pool ADR Decisions lack a parseable `## Fidelity Assertions` block | Add a block with at least one claim/command/expected-exit row (see the stub in `.gzkit/templates/adr.md`); re-run `uv run gz validate --fidelity-presence` |

### `--config-registry`

Config-registry declaration gate (GHI #929). `data/` accumulated 41 top-level
registries read from 93 source modules with no owner, no loader and no coherence
gate. The waiver/grandfather family already had all three via
`data/waiver_ratchet_registry.json`; this scope is its companion for the
remaining policy/threshold family, and the two are **exhaustive** over
`data/*.json` — a registry belonging to neither is fail-closed as the silent
bypass an unowned config surface is.

Four arms, all mechanical:

- **exhaustiveness** — every top-level `data/*.json` is either owned by the
  waiver registry (matched by its filename globs, or declared in its `surfaces`
  list) or declared in `data/config_registry.json`. A file in the waiver
  registry's `excluded` list is deliberately *not* counted as owned: excluded
  means "not a gate-bearing waiver", which is precisely the case that needs an
  owner declared here instead.
- **no phantoms** — every declared registry exists on disk.
- **verified owner** — the declared `owner` is read and confirmed to actually
  reference the registry filename. A registry that merely *listed* owners would
  be a presence check standing in for a state check, which `AGENTS.md` § DO IT
  RIGHT forbids. `kind` selects the channel: `code` verifies a module under
  `src/`, `doc` verifies a markdown surface (used by
  `frontier_model_cards.json`, which is cited by `CLAUDE.md` and the governance
  tuning surfaces but read by no code — recorded honestly rather than asserting
  a module that does not exist).
- **symmetric relation** — `relates_to` must be declared from both sides, giving
  two registries that encode one concept a machine-checked relation instead of a
  reconciliation buried in a `_doc` string no parser reads. The live instance is
  `vendor-manifest.json`'s codex delivery cap against
  `instructions_files_budget.json`'s ceiling, deliberately decoupled by operator
  ruling 2026-07-06.

| Exit | Meaning | Recovery |
|------|---------|----------|
| 0 | Every config registry carries a verified owner | — |
| 3 | A registry is undeclared, phantom, unowned, or asymmetrically related | Declare it in `data/config_registry.json` with an `owner` and a `kind`, or fix the named incoherence |

```bash
uv run gz validate --config-registry
```

### `--waiver-ratchet`

Waiver-ratchet honesty contract (ADR-0.0.73 / OBPI-0.0.73-09), mechanizing
Boundary Invariant #8: every registered waiver/grandfather/baseline surface that
gates a `gz check` step must carry exactly one honesty mechanism, so a waiver
list cannot silently launder "not built yet" into "attested green". The three
mechanisms are:

- **closed-set lock** — every entry carries a non-empty lock field (e.g.
  `added_under`); the set is frozen, new entries forbidden (proven by
  `data/historical_self_close_waivers.json`).
- **dated cutover** — a past ISO `cutover_date` after which the waiver no longer
  applies (proven by `lock_exchange_coupling`).
- **monotonic shrink-ratchet** — a committed `baseline_count` the live list may
  only decrease against (proven by `tautological_test_baseline`).

The scope reads `data/waiver_ratchet_registry.json` and fails closed (exit 3) on
any registered surface lacking or violating its declared mechanism — including a
shrink-ratchet list that GREW past its baseline. It also fails closed on an
on-disk `data/*_waivers.json` / `*_grandfather*.json` file that is **not** in the
registry (the silent-bypass an unratcheted surface is); register it with a
mechanism, or list it under `excluded` with a rationale if it is genuinely not a
gate-bearing waiver. The verb self-registers as a `bound` QC step subject to
`--qc-binding` (no facade-of-the-facade). Wired into the default `gz check`
pipeline.

A count cannot see a swap, so each shrink-ratchet surface is also held to its
identities (GHI #1154). The registry's `identity_baseline`
(`data/waiver_identity_baseline.json`) records the identities each surface held
when it was seeded, and the surface's `identity` entry says how an entry is
identified: `strings` (a list of strings), `keys` (the keys of an object),
`fields` (a list of objects, the named fields joined) or `count-only` (a
disclosed absence of identity, with a `reason`). A surface may carry only
identities the baseline holds or a reviewed record names. A renamed or moved
entry is a new entry, so dropping one entry and adding another fails even though
the count is unchanged. To accept a genuinely new identity, add a record under
`authorizations` in the identity baseline with `data_file`, `identity`,
`reason`, `authorized_by` (`g0` for the operator) and `ruling` (the operator's
words, or the GHI); a record never raises the count, so growth still needs the
`baseline_count` raised in the registry. The audit does not prune the baseline:
a removed entry may return, a new one may not.

```bash
uv run gz validate --waiver-ratchet
uv run gz validate --waiver-ratchet --json
```

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Every registered waiver surface carries a valid honesty mechanism | — |
| 3 | A waiver surface is unratcheted, violates its mechanism (e.g. a shrink-ratchet list grew, or carries an identity its baseline never accepted), or an on-disk waiver file is unregistered | Add/repair the mechanism in `data/waiver_ratchet_registry.json` (or remove the added waiver entries); for a new identity, add a reviewed record under `authorizations` in `data/waiver_identity_baseline.json`; re-run `uv run gz validate --waiver-ratchet` |

### `--gate-callers`

Uncalled-gate inventory and disclosure (GHI #785). A gate can exist, be correct,
have teeth, and never be asked — and an uncalled gate reports nothing, so its
evidence of absence is indistinguishable from a green run. Two instances landed
in one week: the `module-sloc-cap-radon` shrink ratchet had teeth and no caller,
so a 297-SLOC breach shipped in v0.34.2 with every gate green; and
`gz validate --sensitivity` was red on a live brief while `gz check` stayed green.

Every other reachability mechanism polices its **own** membership — the QC
registry fail-closes on an unclassified `gz check` step, the enforcement floor on
an enrolled claim with no negative control, the default-tier fence on a
default-tier scope outside the gate. Each is sound; none can ask *"what exists
that is in none of us?"*. This scope asks it.

Two populations are inventoried: every `explicit`-tier `VALIDATOR_REGISTRY` scope,
and every chore under `.gzkit/chores/` shipping a `.py` gate script. A gate counts
as **called** when any automatic caller surface invokes it — `src/gzkit/quality.py`
(the `gz check` steps), `.pre-commit-config.yaml`, or `.github/workflows/**`. All
three are scanned deliberately: measuring only `gz check` reproduces, one level up,
the single-membership blindness this scope exists to catch.

This is **inventory and disclosure, not enrollment**. Enrolling every uncalled
scope into `gz check` would be wrong — several are deliberately explicit because
they are expensive or single-artifact scoped. Accepted gates are recorded in
`data/uncalled_gate_grandfather.json` with a stated reason, ratcheted shrink-only
via `data/waiver_ratchet_registry.json`. An acceptance records a *disclosed*
absence, not a justified one: the per-scope "does this deserve a caller" ruling is
still owed.

Fails closed (exit 3) on three findings: a gate with no caller and no acceptance;
an accepted gate that has since **gained** a caller (stale acceptance — surrender
it, which is what makes the list drain); and an accepted gate that no longer
exists. Wired into the default `gz check` pipeline, so the inventory is not itself
an uncalled gate.

```bash
uv run gz validate --gate-callers
uv run gz validate --gate-callers --json
```

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Every gate has an automatic caller or a recorded acceptance | — |
| 3 | A gate has no automatic caller and no acceptance, or an acceptance is stale | Wire a caller, or add the gate to `data/uncalled_gate_grandfather.json` with a reason and raise `baseline_count` in `data/waiver_ratchet_registry.json`; re-run `uv run gz validate --gate-callers` |

### `--exemption-controls`

Exemption-control inventory (GHI #797). A gate with an exemption makes **two**
claims — *this is refused* and *this is admitted* — and the enforcement floor
only ever proved the first. Measured at the 2026-08-12 cutover: 28 source files
carried an exemption surface, 55 negative controls were registered, and **0**
exercised an exemption.

Four gates failed on the exemption half in one session — GHI #791, #792, #795,
#796. Two of them (`handoff-resume-unauthorized-*`, `verifier-exit-status-masked`)
had registered, enrolled, **passing** controls for the entire life of their
holes, because those controls assert the rule and never touch the exemption.

`@enforces` carries a three-state `exempts` declaration:

| Value | Meaning |
|---|---|
| *(omitted)* | UNDECLARED — nobody has looked; disclosed in `data/exemption_control_grandfather.json` |
| `"none"` | This gate has no exemption surface; nothing is owed |
| *claim id* | The registered control that exercises this gate's exemption |

The declaration is a claim id rather than prose, so this scope checks a
**reference** rather than grading a description. **Inventory and disclosure, not
enrollment**: the accepted-list is shrink-only, and an entry records a disclosed
absence of a declaration, never a justified one.

```console
uv run gz validate --exemption-controls
uv run gz validate --exemption-controls --json
```

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Every claim declares its exemption half, or is disclosed | — |
| 3 | A claim is undeclared and undisclosed, a declaration names an unregistered control, or an acceptance is stale | Declare it — `exempts="none"`, or the claim id of a control that exercises the exemption. Only if the ruling is genuinely owed, add the claim to `data/exemption_control_grandfather.json` with a reason and raise `baseline_count` in `data/waiver_ratchet_registry.json`; re-run `uv run gz validate --exemption-controls` |

**The population half (GHI #1007)** is `--population-controls` below. A control plants one
violation, so a witness that scans a literal subset of a set declared on another
surface passes it — the session-green gate checked one hook type while
`.pre-commit-config.yaml` declared four (GHI #851). `@enforces` also carries a
three-state `population` declaration:

| Value | Meaning |
|---|---|
| *(omitted)* | UNDECLARED — disclosed in `data/population_control_grandfather.json` |
| `"none"` | The claim ranges over no set declared on another surface |
| *callable* | Returns the members from the declaring surface; the runner plants the violation at every member and requires each finding to name its member |

### `--population-controls`

Population-declaration inventory (GHI #1007), the counterpart of
`--exemption-controls` above. Inventory and disclosure, not enrollment: the
accepted list is shrink-only.

```console
uv run gz validate --population-controls
uv run gz validate --population-controls --json
```

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Every claim declares its population, or is disclosed | — |
| 3 | A claim is undeclared and undisclosed, or an acceptance is stale | Declare it — `population="none"`, or a callable reading the members from the declaring surface. Surrender a stale entry from `data/population_control_grandfather.json` and lower `baseline_count` in `data/waiver_ratchet_registry.json`; re-run `uv run gz validate --population-controls` |

### `--gate-enrollment`

Gate-enrollment inventory (GHI #1155). The enforcement floor verifies the claims
that are present and cannot notice a gate that has **none**: nine of the twelve
gates GHI #1154 lists had no registered claim on the function that was hollow.
This scope reads the population from the code, `VALIDATOR_REGISTRY`, resolves each
scope's deciding function from its runner, and requires a registered `@enforces`
claim to name it (as its `source_fn` or one of its `gate_targets`). Inventory and
disclosure, not enrollment: a scope no claim names is either on the shrink-only
list `data/gate_enrollment_grandfather.json` or a finding.

The same scope inventories four more populations from code
(`gate_population.population_members`): the `_check_*` functions
`gz obpi precomplete` runs, the functions in `gz obpi complete` and `gz closeout`
(including `--ceremony`) that refuse, and the `gz check` steps that run no
`gz validate`. A member's subject is the member plus the gzkit functions it loads
from other modules, one level down; a command's entry point is its own subject.
An unnamed member is disclosed on `data/gate_population_grandfather.json` or is a
finding, under the same stale, dead-pointer and reason arms.

```console
uv run gz validate --gate-enrollment
uv run gz validate --gate-enrollment --json
```

Observed output on 2026-10-02, after the other populations were enumerated:

```text
Validated: gate-enrollment

✓ 101 validate scopes inventoried; 45 named by an enforcement claim, 56
disclosed as unenrolled.
✓ 56 other gates inventoried; 7 named by an enforcement claim, 49 disclosed as
unenrolled.
```

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Every scope and every other gate is named by a claim, or is disclosed | — |
| 3 | A scope or gate is named by no claim and not disclosed, an acceptance is stale, or an entry names a scope or gate that no longer exists | Register an `@enforces` claim whose entrypoint or `gate_targets` name the scope or gate, with a control that fails when its deciding guard is removed. Never add an entry to silence a new one. Surrender a stale entry from `data/gate_enrollment_grandfather.json` or `data/gate_population_grandfather.json` and lower `baseline_count` in `data/waiver_ratchet_registry.json`; re-run `uv run gz validate --gate-enrollment` |

### `--closeout-proof`

Derived closeout-proof view (ADR-0.0.69 / OBPI-0.0.69-03). Recomputes per-REQ
proof for in-closeout ADRs over the three REQ-kind channels every run. Never
reads proof from a stored artifact — proof is always live-computed.

**In-scope ADRs:** those with an active ceremony state file at
`.gzkit/ceremonies/<ADR-ID>.ceremony.json` where `completed_at` is null.

**Three proof channels:**

- **BEHAVIOR** — the REQ must have at least one `@covers("REQ-ID")`-decorated
  test in `tests/`. Missing decorator → unproven.
- **SUPPORT** — the REQ text must cite both a recognized ledger event type
  and a `gz validate --<scope>` command. The ledger must contain that event
  type AND the scope must dispatch clean (exit 0).
- **STRUCTURAL-FENCE** — the parent ADR's `## Boundary Invariants` section
  must contain an anchor for the REQ ID. Missing anchor → unproven.

REQs with no inline `[kind]` tag are always unproven — explicit tags are
required at closeout (ruling 6.2-A).

For failed SUPPORT REQs, the output prints the exact re-run command
(`uv run gz validate --<scope>`) so the failing channel can be reproduced in
one paste. Full stderr inlining is out of scope (ruling 6.2-A).

```bash
# Recompute per-REQ proof for all in-closeout ADRs
uv run gz validate --closeout-proof

# JSON output for machine consumption
uv run gz validate --closeout-proof --json
```

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | All in-closeout ADR REQs are proven across all three channels | — |
| 2 | Dispatch I/O error (validator scope could not be invoked) | Check `gz validate` availability and retry |
| 3 | Any REQ is unproven | Add `@covers` decorator, fix SUPPORT citation, or add Boundary Invariants anchor |

This scope is included in the `gz check` default pipeline (memoized per scope
per run — ruling 6.1-A). The ceremony gate `_gate_closeout_proof` on the
`EXECUTE→ATTESTATION` edge calls this view directly; an unproven REQ blocks
the ceremony's advance to attestation.

### `--deprecated-verb-prescription`

Fails closed when a `gz` verb that announces its own deprecation at runtime is
still **prescribed** by a governed surface — a binding rule, a skill, or a
runbook (GHI #705).

`.gzkit/rules/tool-skill-runbook-alignment.md` Invariant 2 requires a skill's
`gz_command` to resolve to a verb the runbook prescribes for that operator
moment. Nothing checked the **inverse** — that neither still prescribes a verb
the CLI has retired. This scope is that inverse.

The motivating instance: `gz gates` printed *"will be removed in a future
release. Use `gz closeout` instead."* while `governance-core.md` (a rule since folded into `AGENTS.md`)
named it as step 5 of the required workflow order and an
`lifecycle_state: active` skill wrapped it. An agent following the rule
literally was routed onto a deprecated surface with no signal.

**Scanned surfaces** are the governed path only: `.gzkit/rules/**/*.md`,
`.gzkit/skills/**/SKILL.md`, their `src/gzkit/` package sources,
`docs/user/runbook.md`, `docs/governance/governance_runbook.md`, `AGENTS.md`,
and `CLAUDE.md`. Vendor mirrors (`.claude/`, `.agents/`, `.github/`) are
regenerated by `gz agent sync control-surfaces` and follow their canonical
source, so scanning them would report three findings for one edit. Historical
record — `RELEASE_NOTES.md`, ADR packages under `docs/design/` — is never
scanned: a deprecated verb named there is a true statement about the past, not
a live prescription.

**Escape marker.** A line carrying `deprecated-verb-ok` is skipped, so a rule
that *documents* a deprecation can name the verb without tripping the gate it
describes.

The registry of deprecated verbs is `src/gzkit/governance/deprecations.py`,
which is also what renders the runtime notice — one source, so the CLI cannot
announce a retirement no governed surface hears about.

```bash
uv run gz validate --deprecated-verb-prescription
```

Exit 0 when clean; exit 3 naming each file, line, deprecated verb, and its
successor.

### `--okf-conformance`

Checks OKF (Open Knowledge Format) conformance for the **generated bundle only**
(ADR-0.30.0 / OBPI-0.30.0-03). The OKF bundle is an orientation layer — a typed,
navigable map over documentation knowledge — never an authority surface.

**Generated-bundle-only boundary (parent ADR Boundary Invariant 2).** The scope
recognizes a bundle *structurally*: a directory under `.gzkit/` that contains a
reserved `index.md` **and** at least one type-bearing concept doc. It NEVER keys
off an `okf/`-format folder name (bundles are domain-named, e.g.
`.gzkit/governance/knowledge/`), and it NEVER scans or gates authored source
documents under `docs/` — a source doc with no OKF frontmatter is **not** a
conformance failure.

**What it checks within a detected bundle:**

- Every non-reserved markdown file has parseable YAML frontmatter and a non-empty
  required `type` field.
- Reserved files (`index.md`/`log.md`) have parseable frontmatter.

On a failure the finding names the offending **file** and **field** (`frontmatter`
or `type`).

> **Orientation, never authority (Boundary Invariant 1 — STRUCTURAL-FENCE).** This
> scope validates the bundle's own well-formedness and nothing else. No
> `gz validate` scope, gate, or closeout step consumes OKF `type`/tag/link data as
> enforcement evidence for any other governance claim — truth lives in canon
> (Layer-1) and the ledger (Layer-2); the bundle is a Layer-3 navigation aid.

**Usage:**

```bash
# Clean generated bundle: the conformance scope passes
uv run gz validate --okf-conformance

# The scope takes no path argument: it only ever checks detected bundles under
# `.gzkit/`. Authored source docs under `docs/` (which carry no OKF frontmatter)
# are never scanned and so are never flagged.
```

**Exit codes:**

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Every detected bundle conforms (or no bundle present) | — |
| 3 | A generated-bundle file has unparseable frontmatter, an empty/missing `type`, or a malformed reserved `index.md`/`log.md` | Re-generate the bundle from its sources, or fix the named file/field |

**Related:** ADR-0.30.0 / OBPI-0.30.0-03 (OKF conformance validator).

### `--rendition-freshness`

Flag when the corpus for a surface no longer matches the committed rendition it was
attested against — i.e. the rendition can no longer be proven to derive from the current
corpus. This is a **content** comparison: the corpus content-fingerprint frozen at commit
time in the provenance sidecar (`.gzkit/renditions/<surface>/<consumer>.corpus.json`) is
compared against the corpus's current fingerprint (SHA-256 of the canonical corpus
serialization). Drift is a mutated corpus **or** a rendition with no provenance sidecar
(derivation unproven). This replaces the prior file-modification-timestamp comparison
(repudiated 2026-06-16: a `touch` passed, a content change could pass).

**Strength.** The gate fails closed (exit 3, emitting `composition_drift_detected`) at full
strength. While the MX hangar is open it is advisory: drift prints a WARNING to stderr and
the gate exits 0 (OBPI-0.0.74-09 retired the warn-mode staging flag). Runs in the default
`gz check` build (OBPI-0.0.37-22).

**Usage:**

```bash
gz validate --rendition-freshness
```

**Exit codes:**

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Renditions agree with the corpus fingerprint (or drift, while the MX hangar is open) | — |
| 3 | Corpus drifted from the committed fingerprint | Land the corpus into every routed consumer: `gz content land <surface> --attestor … --attestation-text …`, then `gz agent sync control-surfaces` |
| 3 | Integrity: the committed rendition's bytes are not the bytes attested, or the sidecar carries no rendition fingerprint | The rendition was written outside the promotion seam. Recompose the intended content with `gz content compose <surface> --consumer <c> --candidate <file>`, then `gz content commit <surface> --consumer <c> --attestor … --attestation-text …` |

**When to use:** After `gz content remember` appends a corpus entry, before `gz agent sync
control-surfaces`, or to diagnose a `gz check` Rendition freshness warning.

**Related:** ADR-0.0.37 (CMS pipeline), OBPI-0.0.37-22 (this gate), `gz content commit`
(freezes the fingerprint this gate checks), `--rendition-floor-coherence`, `--invariant-coherence`.

### `--rendition-floor-coherence`

Fail-closed when a committed rendition omits an invariant-tier corpus entry. For every
`.gzkit/renditions/<surface>/<consumer>.md` artifact, asserts that each `tier: invariant`
entry of the surface's corpus (`.gzkit/corpus/<surface>.jsonl`) appears **verbatim** in the
rendition text. This is a complementary content witness to `--rendition-freshness`: floor
coherence proves the rendition carries canon's invariant floor (presence of every
invariant-tier entry), while freshness proves the rendition still corresponds to the
current corpus as a whole (the frozen fingerprint matches). Emits
`composition_drift_detected` naming the missing entry ids on violation.

Runs in the default `gz check` build (GHI #623, corrective to ADR-0.0.37).

**Usage:**

```bash
gz validate --rendition-floor-coherence
```

**Exit codes:**

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Every committed rendition carries its corpus invariant floor verbatim | — |
| 3 | A rendition omits one or more invariant-tier corpus entries | Entry in a corpus-owned section: `gz content land <surface> --attestor … --attestation-text …`, then `gz agent sync control-surfaces`. Entry in an unowned section (carried forward from the prior rendition, so land refuses): `gz content compose <surface> --consumer <c> --candidate <file>` with the entry verbatim, then `gz content commit` |

**When to use:** Before attesting an ADR-0.0.37 closeout, or to prove a committed rendition
genuinely derives canon's invariants rather than passing a timestamp-only freshness check.

**Related:** ADR-0.0.37 (CMS pipeline), GHI #623 (corrective gate), `--rendition-freshness`,
`--invariant-coherence`.

### `--rendition-lineage`

Fail-closed when a committed rendition's `corpus-owned` sections no longer derive from the
effective corpus. For every `.gzkit/renditions/<surface>/<consumer>.md` artifact whose
surface carries both a corpus store and an ownership declaration, this gate re-derives each
section the declaration marks `corpus-owned` by calling the composer's `generate_candidate`
against the *current* effective corpus and the *current* declaration, then byte-compares the
regeneration against the committed section text. This is a **derivation** check, distinct
from `--rendition-floor-coherence`'s **presence** check: floor coherence asks whether an
invariant entry's text appears *somewhere* in the rendition (a substring test), while this
gate asks whether an owned *section's* text equals what the corpus materializes for that
section (a per-section equality test) — hand-authored prose pasted into an owned section can
leave floor coherence green while this gate fires. Sections the declaration marks `unowned`
are never compared; their bytes are measured and reported as debt, never a violation.

**Never fails on unowned sections; never lowers a section's ownership to clear a finding.**
Un-owning a section is not a repair this gate ever prescribes — the declaration's scope
changes only through the ownership raise-path (OBPI-0.35.0-04), as a deliberate governed
move.

**Ungraded disclosure, not failure (operator ruling 2026-09-11).** A surface that declares
one or more `corpus-owned` sections but carries no committed `<consumer>.lineage.json`
sidecar has nothing this gate can grade those sections against — counting them as proven
coverage would claim a witness that does not exist, and failing on them would hold the gate
red for an artifact OBPI-0.35.0-07 has not published yet. Both are refused: those sections are
counted UNGRADED, disclosed on the advisory channel with their own three-part recovery prose,
and excluded from the owned-coverage numerator. Owned-section drift wherever a committed
lineage sidecar *does* exist stays fail-closed at full strength regardless.

**Coverage is declared every run, never implied.** Every invocation emits one advisory line
carrying sections owned/total, bytes owned/total, the resulting percentage, and any
ungraded section/byte counts — computed at run time from the declaration and the committed
text, never stored. This is how the gate's necessarily partial reach stays legible rather
than a scope nobody stated.

**Severity resolves through the shared MX checkpoint** (OBPI-0.0.74-09): advisory inside the
MX maintenance hangar (`.gzkit/mx.json` present), fail-closed at full strength outside it —
the same honor-the-marker behavior every `gz check`/`gz validate` scope inherits by default.
Runs in the default `gz check` build (`data/check_scope_membership.json` `in_check`).

**Usage:**

```bash
gz validate --rendition-lineage
```

**Exit codes:**

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Every graded owned section derives from the effective corpus (or no surface declares ownership yet, or every declared section is disclosed UNGRADED for want of a committed lineage sidecar) | — |
| 3 | A committed owned section's bytes differ from the corpus regeneration | Capture the wording in canon (`gz content remember <surface> ...`), then land it: `gz content land <surface> --attestor … --attestation-text …`, then `gz agent sync control-surfaces` |
| 3 | The corpus refuses to materialize a candidate for a declared surface | Repair the refusal the generator names (for example retire a duplicate live invariant with `gz content retire`). `land` runs the same generator and refuses the same way until then. Then land and sync as above |

**When to use:** After editing corpus entries for a surface that declares `corpus-owned`
sections, before attesting an ADR-0.35.0 closeout, or to diagnose a `gz check` Rendition
lineage warning.

**Related:** ADR-0.35.0 § Decision item 4 (this gate), OBPI-0.35.0-06 (this gate's OBPI),
OBPI-0.35.0-04 (ownership declaration and raise-path), OBPI-0.35.0-07 (the publication path
this gate's committed-lineage requirement anticipates), `--rendition-floor-coherence`,
`--rendition-freshness`, `.gzkit/rules/mx-mode.md` (MX checkpoint honor-the-marker behavior).

### `--corpus-retirement-witness`

Fail-closed when a corpus retirement changed canon with no Layer-2 witness naming it.
For every entry in `.gzkit/corpus/<surface>.jsonl` carrying a `retires` or `supersedes`
pointer, asserts that the ledger holds a `corpus_entry_retired` **or**
`corpus_retirement_reconciled` event whose `retired_entry_id` equals that pointer's
target. One error per unwitnessed retirement, so a repair pass can act per subject.

A retraction row **is** a canon change — `Corpus.retired_ids()` folds it and the target
leaves the effective corpus — so `AGENTS.md` § Architectural Boundaries #6 requires it to
trace to Layer 2. Two ingresses break that: a row appended by hand, so `gz content retire`
never runs (GHI #885), and the verb dying between its corpus write and its ledger appends
(GHI #878). Both leave one signature, which is why one gate detects both.

**This is a subject-bound check, not a presence check.** A witness matches a tombstone by
`retired_entry_id`, never by event type alone. Measured on this repository 2026-08-26
before the gate landed: twelve corpus rows carried a retirement pointer, five
`corpus_entry_retired` events existed, and seven retirements had no witness at all — while
every validator in the tree read green, because nothing compared a witness to the id it
claimed to witness. `AGENTS.md` § DO IT RIGHT: *"A PRESENCE CHECK ANSWERS 'is something
armed', NEVER 'did the governed procedure run'."*

Runs in the default `gz check` scope rather than flag-gated: the class it catches produced
seven live instances while every gate read green, so an explicit-only check would be inert
exactly where inertness caused the defect.

**Usage:**

```bash
gz validate --corpus-retirement-witness
```

**Exit codes:**

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Every corpus retirement has a witness naming the id it retired | — |
| 3 | One or more retirements changed canon with no Layer-2 witness | Run `gz content reconcile-retirements <surface>` |

**When to use:** It runs in `gz check`, so the usual encounter is a failure. Invoke it
directly after any corpus mutation that did not go through `gz content retire`, or to
confirm a reconciliation pass converged.

**Related:** GHI #885 (bypass ingress, seven live instances), GHI #878 (partial-write
window), `gz content reconcile-retirements` (the repair arm), `--rendition-floor-coherence`,
`--ledger`.

### `--invariant-coherence`

Diff deterministic playback of the committed rendition against the committed rendered
surface (`AGENTS.md`). Fails closed (exit 3) on drift; emits `composition_rendered`
on every run (when a committed rendition exists); additionally emits
`composition_drift_detected` on drift.

Re-pointed in OBPI-0.0.37-22 from registry-re-render byte-compare to
rendition-playback-vs-committed-surface diff. Bootstrap-safe: exits 0 when no
committed rendition exists.

**Usage:**

```bash
gz validate --invariant-coherence
```

**Exit codes:**

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Committed rendition matches AGENTS.md (or no rendition yet) | — |
| 3 | Playback of committed rendition differs from committed AGENTS.md | `gz agent sync control-surfaces` to replay; to keep the edit, capture it in canon (`gz content remember AGENTS.md …`) and land it (`gz content land AGENTS.md --attestor … --attestation-text …`) before the sync |

**Related:** ADR-0.0.37 (constitutional invariant composition), OBPI-0.0.37-22
(rendition playback gate), `--rendition-freshness`.

### `--invariant-witness`

Resolves every registered constitutional invariant's `structural_witness` against the
commands this CLI actually registers. A `ConstitutionalInvariant` in
`.gzkit/invariants/*.json` names, in that field, the gate that mechanically enforces its
claim; an invariant whose witness does not exist claims enforcement it does not have —
the structural-witness theater ADR-0.0.37's closeout audit named (GHI #623). Runs under
bare `gz validate` as a default scope, and is therefore in `gz check`.

Two witness shapes resolve:

- `gz validate --<scope>` — checked against registered `VALIDATOR_REGISTRY` stems.
- `gz <verb> [<subverb>...]` — checked against registered parser leaf paths.

A trailing parenthetical is documentation rather than part of the command and is
stripped before resolution (`gz obpi complete (stage 5)` → `gz obpi complete`). Every
witness of every entry is checked: a resolvable first witness does not excuse a vapor
second one. Bootstrap-safe — a project with no `.gzkit/invariants/` yields no findings.

The validator dates from GHI #623 but had no CLI wiring until GHI #746: its only caller
was its own fence test, which left it unable to run in `gz check` and — the closed
loop — unable to be named as a `structural_witness` itself, since the resolver rejects
unregistered scopes.

**Usage:**

```bash
gz validate --invariant-witness
```

**Exit codes:**

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Every registered invariant's witness resolves to a registered command | — |
| 3 | An invariant names a witness that resolves to no registered command | Register the command that enforces the claim, or correct the witness to name the gate that already does (`gz validate --help` lists registered scopes); if nothing enforces the claim, retire the entry rather than leave it standing |

**Related:** ADR-0.0.37 (constitutional invariant composition), `--invariant-coherence`,
`--cli-alignment` (verb resolution in operator docs).

### `--brief-reconcile`

Validates the OBPI brief corpus against project shape across five drift dimensions. Detects:
(1) OBPI frontmatter incoherence, (2) lane mismatches between frontmatter and body,
(3) scaffold-template defaults that were never replaced, (4) missing or orphaned brief files,
and (5) parent ADR/OBPI reference drift. Fail-closed (exit 3) when any dimension detects drift.

**Usage:**

```bash
gz validate --brief-reconcile
```

**Exit codes:**

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Brief corpus clean across all five dimensions | — |
| 3 | Drift detected in one or more briefs | Inspect the error message and update the affected brief's frontmatter, body structure, or parent references |

**Related:** OBPI-0.0.37-05 (brief reconciliation engine).

### `--brief-structure`

Asserts that every **live** OBPI brief satisfies the `BriefStructure` schema — that
it carries the structured frontmatter (`allowlist`, `reqs`, `verification`) and that
the values validate, rather than falling back to `LegacyBriefShape` and being
regex-scraped out of the markdown body. Fail-closed (exit 3) on any non-conformant
live brief.

Terminal briefs (`Completed`, `attested_completed`, `Abandoned`, `Withdrawn`,
`archived`, `Superseded`, `Validated`, `Promoted`) are **out of scope**: a sealed
record's only available repair would rewrite an attested governance artifact. Same
scoping as `--brief-reconcile` (GHI #707) and `--brief-command-shape` (GHI #550).

**Usage:**

```bash
gz validate --brief-structure
```

**Observed output:**

```console
$ uv run gz validate --brief-structure
Validated: brief_structure

✓ All validations passed (1 scopes).
```

**Exit codes:**

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Every live brief satisfies `BriefStructure` | — |
| 3 | A live brief is missing or has malformed structured frontmatter | `uv run python scripts/migrate_brief_frontmatter.py --dry-run`, then run without `--dry-run` |

Runs in the default `gz check` pipeline as **Brief structure**.

**Related:** GHI #615 (schema built but never enforced), ADR-0.0.37-04 (`BriefStructure`).

### `--brief-size`

Measures every **live** OBPI brief on five dimensions and fails closed (exit 3) on
any that exceeds its declared bound:

| Dimension | What is measured |
|-----------|------------------|
| `reqs` | Distinct REQ ids in `## Acceptance Criteria` |
| `requirements` | Numbered items in `## Requirements (FAIL-CLOSED)` |
| `allowed_paths` | Distinct entries in `## Allowed Paths`, as the scope hook reads them |
| `contract_bytes` | Bytes of the brief before `## Evidence` |
| `total_bytes` | Bytes of the whole brief |

The first four describe the brief as authored, so a brief born too large is refused
before its run starts. `total_bytes` includes `## Evidence`, so a run that only
appends to its brief is stopped as well.

The bounds are the table in `src/gzkit/brief_size_bounds.json`, which ships in the
package and records the corpus measurement each bound was derived from. A project
may hold ceilings for briefs that were already over a bound at cutover, in
`data/brief_size_grandfather.json`. A ceiling admits its own brief on its own
dimension up to the recorded value and nothing else; entries and values may only be
removed or lowered (`gz validate --waiver-ratchet` holds the entries,
`tests/governance/test_brief_size.py` holds the values). A ceiling file that cannot
be read is itself a finding and admits nothing.

Terminal briefs are **out of scope**, for the reason `--brief-structure` gives.

**Usage:**

```bash
gz validate --brief-size
```

**Observed output:**

```console
$ uv run gz validate --brief-size
Validated: brief_size

✓ All validations passed (1 scopes).
```

**Exit codes:**

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Every live brief is inside its bounds or its recorded ceilings | — |
| 3 | A live brief exceeds a bound or a ceiling, or the ceiling file is unusable | Split the brief under its parent ADR or cut it back, then re-run `gz validate --brief-size` |

Runs in the default `gz check` pipeline as **Brief size**.

**Related:** GHI #1196 (no size bound was measured at authoring or during a run),
`docs/governance/GovZero/obpi-decomposition-matrix.md` (the rule this scope witnesses).

### `--mx-hardening`

Runs the Maintenance Hangar's hardening guards (ADR-0.0.74 Decision item 14) over the
ledger's open MX sessions. Three of the four guards shipped with no caller, so the
hangar's bounds bounded nothing (GHI #1257); this scope is their caller in `gz check`,
and the session orientation announces the same findings at session start.

| Guard | Finding | Disposition |
|-------|---------|-------------|
| `mx-ttl-max-open` (lease) | An open session past its lease, the `mx-session` lock's TTL | Announced, never grounds; booked once as `mx_session_lease_expired` at session start |
| `mx-debt-aging` | The age of the advisory debt, from the first safe-mode open under the open session's contract (a session cycle keeps it, GHI #1258); a session without a contract ages alone | Announced at a rising level, never grounds |
| `mx-dangling-state` | A session open in the ledger with `.gzkit/mx.json` missing | Exit 3 outside the hangar |
| `mx-ttl-max-open` (max-open) | More than one session open at once | Exit 3, in or out of the hangar (CRITICAL) |

A session past its lease is never evicted (operator ruling 2026-10-18), and neither the
lease nor the debt blocks `gz mx exit`: exit holds the marker, marked `exiting`, through
its full-strength re-run, so the session it is closing is never a dangling state. Each
guard resolves its route through the shared MX checkpoint; announcements are
`[advisory]` lines and change no exit code.

**Usage:**

```bash
gz validate --mx-hardening
```

**Observed output** (safe mode open past its lease):

```console
$ uv run gz validate --mx-hardening
[advisory] mx-hardening [mx-ttl-max-open, WARNING]: MX session 696ca9a4-7b6b-4d3a-8611-0da2766bf075 is past its lease (24h, the session lock's TTL). Expiry is booked as `mx_session_lease_expired` and announced, never evicted (GHI #1257, operator ruling 2026-10-18). When the work is done, close the hangar with `gz mx exit` through the gz-mx skill.
[advisory] mx-hardening [mx-debt-aging, WARNING]: MX session 696ca9a4-7b6b-4d3a-8611-0da2766bf075 has carried advisory debt for 29.3h at WARNING: every guard outside gate5_invariants has been advisory that long (ADR-0.0.74 item 14, debt aging). When the work is done, close the hangar with `gz mx exit` through the gz-mx skill, which re-runs them at full strength.
Validated: mx_hardening

✓ All validations passed (1 scopes).
```

**Exit codes:**

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | No grounding finding; announcements, if any, are printed | — |
| 3 | A dangling session outside the hangar, or more than one open session | Restore the marker the session's `mx_session_opened` event binds, then close it with `gz mx exit` through the gz-mx skill |

Runs in the default `gz check` pipeline as **MX hardening**.

**Related:** GHI #1257, ADR-0.0.74 (MX hangar), `gz mx` (the lease and the exit),
`.gzkit/rules/mx-mode.md`.

### `--astral-discipline`

The witness of RO-9 ([`harbor-ro9-astral-toolchain.md`](../../governance/harbor-ro9-astral-toolchain.md),
with uv's rules in [`harbor-ro9-uv-project-norms.md`](../../governance/harbor-ro9-uv-project-norms.md)):
each fact is declared once, in the place uv, Ruff and ty read it, and every restatement is removed rather
than validated against its copies. The rules:

| Rule | Finding |
|------|---------|
| `version-home-missing`, `version-below-floor` | No `requires-python` floor or `.python-version` pin, or a pin below the floor |
| `version-restated`, `version-disagrees` | A Python version stated anywhere else (Ruff or ty targets, workflow `python-version:`, `uv python install <version>`, a skill), unless `data/astral_exceptions.json` registers it, and then it must agree |
| `deferred-annotations-unbanned` | A `requires-python` floor of 3.14 or above whose Ruff config (`ruff.toml`, `.ruff.toml` or `[tool.ruff]`) does not ban `__future__.annotations` through `flake8-tidy-imports` `banned-api`; 3.14 defers every annotation, so PEP 563's import does nothing |
| `lock-unchecked` | Automation runs `uv sync` without `--locked` |
| `malware-check-off` | A workflow runs `uv sync` or `uv run` without `UV_MALWARE_CHECK` set to `1`, so uv installs a newly locked version without asking OSV whether it is malware |
| `pip-in-project` | `pip`, `uv pip` or a `requirements*.txt` beside the lock |
| `setup-python` | A workflow installs Python with `actions/setup-python` instead of uv |
| `dev-tool-in-extra` | Development tooling in `[project.optional-dependencies]` instead of `[dependency-groups]` |
| `tool-outside-lock` | A locked tool run through `uvx` or by bare name from `PATH` |
| `unused-dependency` | A development dependency nothing invokes |
| `non-astral-unregistered`, `exception-without-reason`, `exception-stale` | A non-Astral tool missing from the exception register, registered without a reason, or registered after it left |
| `build-backend-not-uv`, `publish-not-uv` | A build backend other than `uv_build`; publishing through anything but `uv publish` |
| `ty-rule-off-untracked` | A rule the locked ty ships off (`Default level: ignore` in `ty explain rule`) that `[tool.ty.rules]` neither sets to `warn` or `error` nor `data/ty_strictness.json` tracks (GHI #1332) |
| `ty-option-off-untracked` | A strictness option the inventory classifies, not at its strict value under `[tool.ty.analysis]` and tracked by no issue |
| `ty-strictness-adopted-but-tracked`, `ty-strictness-unknown`, `ty-strictness-inventory` | A tracked rule or option already on; an inventory rule ty does not ship off, or an analysis option set but unclassified; gzkit's tree without the inventory, or one that does not parse |

The `ty-*` rules read `data/ty_strictness.json`, which tracks ty's switched-off strictness, and are
never held by the baseline: the inventory is their tracking. They bind in gzkit's tree and in a project
that carries the inventory. ty's binary lists no options, so the dependency-currency chore's
`check_currency.py --ty-options` gate compares the inventory with ty's published schema.

Today's violations are held by `data/astral_discipline_baseline.json`, a shrink-only ratchet in
`data/waiver_ratchet_registry.json` keyed by rule, file and subject; RO-9 closes when it is empty. In
gzkit's own tree the same rules also run against the project `gz init` scaffolds. A tree with no baseline
(an adopter before RO-9 tranche 7) has its violations announced as `[advisory]` lines, not failed.

**Usage:**

```bash
gz validate --astral-discipline
```

**Observed output:**

```console
$ uv run gz validate --astral-discipline
Validated: astral_discipline

✓ All validations passed (1 scopes).
```

**Exit codes:**

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Every violation is baselined exactly | — |
| 3 | A violation the baseline does not hold, or a dead, shrunk or duplicated row | Remove the restatement or route the tool through uv as the rule names; lower or delete a shrunk row |

Runs in the default `gz check` pipeline as **Astral discipline**.

### `--complexity-ceiling`

Xenon's C/C/C contract, re-derived over Lizard's native function scores when RO-9 tranche 4 retired
xenon and Radon ([`harbor-ro9-astral-toolchain.md`](../../governance/harbor-ro9-astral-toolchain.md),
GHI #1183). Three parts, each held at the cyclomatic ceiling Ruff enforces as `C901`,
`[tool.ruff.lint.mccabe] max-complexity`:

| Finding | Meaning |
|---------|---------|
| `function` | A function's cyclomatic complexity exceeds the ceiling |
| `module-mean` | A module's arithmetic mean over its functions exceeds the ceiling (a module with no functions has no mean) |
| `overall-mean` | The function-weighted mean over every shipped function exceeds the ceiling |
| `unmeasured` | A function the parser finds that Lizard does not measure (an inline suite, which can also hide the functions after it); a body of `...` alone is exempt |
| `unparseable` | A shipped module that does not parse |

The population is the Python the uv_build wheel ships, read from the predictor `--distribution` reads; a
project not built by uv_build is clean. A project that ships code and declares no `max-complexity` is
refused. Values compare unrounded, and a value equal to the ceiling passes.

Cognitive complexity is the second leg, scored by gzkit's `gz-mindload` library over CPython's `ast` to the SonarSource
specification (complexipy was retired for it on 2026-10-22). A project opts in with
`complexity.cognitive_ceiling` in `.gzkit.json`; unset, the leg does not run. Functions over the
ceiling are held at their score by `data/cognitive_complexity_baseline.json`, keyed by POSIX path and
qualified name, a shrink-ratchet that stays exact:

| Finding | Meaning |
|---------|---------|
| `cognitive` | A function scores above the ceiling and no row holds it, or above the row that holds it |
| `cognitive-held` | A row holds more than its function now scores, holds a function that is gone, or holds one at or under the ceiling: lower or delete it |
| `cognitive-baseline` | The baseline file is malformed or holds one function twice |

**Usage:**

```bash
gz validate --complexity-ceiling
```

**Observed output:**

```console
$ uv run gz validate --complexity-ceiling
Validated: complexity_ceiling

✓ All validations passed (1 scopes).
```

**Exit codes:**

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Every shipped function, module mean and the overall mean are at or under the ceiling | — |
| 3 | A finding above | Split the function or module the message names (`gz complexity advise` diagnoses it), or declare `max-complexity` |

Runs in the default `gz check` pipeline as **Complexity ceiling**.

**Related:** [`harbor-ro9-astral-toolchain.md`](../../governance/harbor-ro9-astral-toolchain.md), `data/astral_exceptions.json`.

### `--id-seam`

The witness of the identity seam (drydock RO-2,
[`harbor-ro2-identity-seam.md`](../../governance/harbor-ro2-identity-seam.md)). One grammar
body per kind lives in the identifier module, `gzkit.core.domain.identifiers`, which
`gzkit.core.models` re-exports, and one resolver and parent lookup in
`gzkit.core.id_resolver`; nothing outside them spells the grammar of a record kind of the
requirements model § 13.2 (`REQ`, `FIX`, `TASK`, `WP`, `RP`, `WO`, `RO`, `RTS`, `FP`, `GZ`,
`ADR`, `TAG`, `ENT`, `DSC`, `D`) or of the legacy `OBPI`, or derives a parent from an id's
spelling (RP-0002). A kind is read where an id opens, after a regex escape such as `\b` too,
and never inside a word or a character class. The scope runs three checks:

| Check | Finding | Disposition |
|-------|---------|-------------|
| Scan | A regex literal or `pattern=` keyword encoding an id grammar, a split, slice or prefix rewrite of an id (`parent`), an id-shaped f-string composing one (`compose`), or a call to the seam's marked spelling fallback, `spelled_parent` or `spelled_chain` (`spelling`), under `src/gzkit` outside the seam | Exit 3 unless `data/id_seam_baseline.json` holds the site, keyed by file, enclosing symbol and kind |
| Baseline | A baseline row whose sites are gone or fewer | Exit 3: the baseline only shrinks and carries no dead rows |
| Resolution | A `@covers` REQ, a scenario `@REQ-…` tag, or a brief frontmatter OBPI or ADR id that names no single artifact | Exit 3 |

The baseline is a `shrink-ratchet` in `data/waiver_ratchet_registry.json`; RO-2 closes when
it is empty. An embedded hook script (a string handed to `dedent`) is parsed and scanned
as the Python it is, a template's `@NAME@` markers read as the names they stand for.

**Usage:**

```bash
gz validate --id-seam
```

**Observed output:**

```console
$ uv run gz validate --id-seam
Validated: id_seam

✓ All validations passed (1 scopes).
```

**Exit codes:**

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Every site is baselined exactly and every cited id resolves | — |
| 3 | A new site, a dead or shrunk baseline row, or an unresolved id | Import the grammar body from `gzkit.core.models` or call `gzkit.core.id_resolver`; lower or delete a shrunk row; correct the citation |

### `--identifier-kinds`

The witness of the one rule for every record id (`RP-0002`,
[`harbor-ro2-identity-seam.md`](../../governance/harbor-ro2-identity-seam.md) § The identifier
module's design). The requirements model's
[§ 13.2](../../governance/ieee/requirements-model.md#132-identifiers) lists every record kind with
its forms and minimum widths, and `gzkit.core.domain.identifiers` holds one class per kind and
derives the table of kinds from them. The scope reads the model's table and holds it, row by row
and in order, to the derived table: the kinds, each form written in backticks in the Form cell,
and each number in the Minimum width cell (`none` reads as no width). A change on either side
alone fails, so neither the canon nor the code moves without the other.

**Usage:**

```bash
gz validate --identifier-kinds
```

**Observed output:**

```console
$ uv run gz validate --identifier-kinds
Validated: identifier_kinds

✓ All validations passed (1 scopes).
```

**Exit codes:**

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | § 13.2's table and the module's classes agree | — |
| 3 | A kind, form or minimum width disagrees, or § 13.2's table is missing | Correct the side that is wrong, by ruling where the canon changes; restore a missing table from git |

Runs in the default `gz check` pipeline as **Identifier kinds**.

**Related:** [`harbor-ro2-identity-seam.md`](../../governance/harbor-ro2-identity-seam.md),
ADR-0.0.10 (the identity layer the seam extends).

### `--one-home-terms`

The term half of the one-home witness (`RP-0002`; the contract's line under `RP-0002` on
§ List of discrepancies). The requirements model's
[§ 13](../../governance/ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14) is the one
home of the work, repair and catalog taxonomy, and a units-of-work term or identifier grammar
defined anywhere else is a defect. `--identifier-kinds` holds the grammar's code half to § 13.2;
this scope refuses a second home in the live text.

The vocabulary is read from § 13 on every run: each level and record of § 13.1's level table,
each retired name of § 13.5 whose successor is one of those records, and each kind of § 13.2.
A definition is one of three Markdown shapes: a table row whose first cell is the term (the
header row excepted), a bold lead (the bold term followed by a colon, a dash, *is*, *are* or
*means*, or the bold term ending in a period), or a heading that is the term followed by a
paragraph. A plural reads as its term and a linked term as its text; a backticked subject is a grammar when it is a § 13.2
kind's form with placeholders, never a record's own id. A row, line or paragraph that links
§ 13 (`requirements-model.md#13…`) points at the home and passes, and code fences are not read.

It reads every Markdown file under `docs/` and the canonical `.gzkit` skills, rules, personas,
agents, templates and chores, the root `AGENTS.md`, `CLAUDE.md` and `README.md`, and the
requirements model outside its home, where a link to § 13 is an in-document anchor (`](#13…`). It
does not read the home, § 13 and the level table of § 12 that § 13 adopts, dated records (a path part carrying an ISO date, a
`harbor-` record, the pages that close themselves as dated records, the records of rulings
§ 13 later superseded, `proofs`, `archive`, `sources` and `raw`), or the record stores
`docs/rnd`, `docs/design/adr` and `docs/releases`.
Today's definitions sit in the shrink-only `data/one_home_terms_baseline.json`, keyed by file
and term; a definition it does not hold fails, and so does a row whose definitions are gone or
fewer.

**Usage:**

```bash
gz validate --one-home-terms
```

**Observed output:**

```console
$ uv run gz validate --one-home-terms
Validated: one_home_terms

✓ All validations passed (1 scopes).
```

**Exit codes:**

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Every definition outside § 13 is one the baseline holds, and no row is dead | — |
| 3 | A definition the baseline does not hold, a dead or doubled row, or § 13 missing | Link the definition to § 13, reword it, or move it into § 13 by ruling; lower or delete a dead row and the registry's `baseline_count`; restore § 13 from git |

Runs in the default `gz check` pipeline as **One-home terms**.

**Related:** `--identifier-kinds` above,
[`requirements-model.md` § 13](../../governance/ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14).

### `--catalog`

Validates the requirements catalog under `data/catalog/`, the store
`docs/governance/ieee/requirements-model.md` rules and
`docs/governance/harbor-ro3-requirements-store.md` specifies, and fails closed
(exit 3) on any finding:

| File | Holds |
|------|-------|
| `families.json` | The family legend, decision 8.3's eleven families in their product and common bands |
| `capabilities.json` | Capabilities (`SES1`), each a named grouping of outcomes with a scope that never carries work, naming its family in its `family` field (empty until the operator's word creates the first, when a real outcome needs it; `docs/governance/harbor-ro11-intake.md`, rulings 5 to 7) |
| `outcomes.json` | Outcomes, each `OUT-nnnn-<slug>` beside its code, a member of one capability named in its `capability` field, naming its `source` (the door it entered by and the record behind it), its `modules` and its `specification` (empty until RP-11's intake admits one) |
| `reqs.json` | `REQ-nnnn-<slug>` requirements, one sequence, each marked `catalog` (a member of one outcome, empty until RP-11's intake authors one) or `repair` (held on its repair package, written by `gz wp req new`; RP-12 ruling 45) |
| `externals.json` | The roster of external boundaries an outcome may depend on as `external:<slug>` (empty until one is needed) |
| `delivery_events.json` | The forward rule's delivery event types and its cutover timestamp |
| `work_packages.json` | `RP-/WP-nnnn-<slug>` work packages, work or repair, each with its formal work package and objective quality evidence (empty until RO-5's verbs author them; `docs/governance/harbor-ro5-work-packages.md`) |
| `orders.json` | `RO-/WO-nnnn-<slug>` orders, each naming the work package it sits in, its aliases, its purpose and its procedure (empty until `gz wp order new` writes one; `docs/governance/harbor-ro12-contractor-kit.md`, rulings 43 to 49) |
| `return_to_service.json` | `RTS-nnnn-<slug>` return to service packages, one per opening of the out-of-service flag, each naming why, its specification (a contract or the check level C or D) and the packages it carries (written by `gz mx rts`; W32) |

The structure checks:

- each file is read through the registry seam and validated against its committed
  schema, `src/gzkit/schemas/catalog_<kind>.json`, which is the projection of its
  model in `gzkit.models.catalog`;
- family, capability and outcome codes and REQ ids are unique within their file, a
  retired capability or outcome included, since a retired code is kept so it is
  never reused;
- each record's parent is read from its field, never from its code's spelling (W3):
  a capability's `family` is in the legend and its code opens with that family's
  (`SES` in `SES1`); an outcome's `capability` is in `capabilities.json` (RP-11
  ruling 7) and its code opens with that capability's (`SES1` in `SES1.4`);
- an outcome's `OUT-` id and its number are used once, a retired outcome's
  included, and each of its `modules` names a literal path (requirements model
  § 13.6; RP-11 ruling 1);
- an outcome's `source` names its record in its door's form, and the record
  exists: a feature package's `FP-` id (refused until RP-4 lands the feature
  package store), an R&D run record and decision heading
  `docs/rnd/<run>.md#<decision>`, a `DSC-` line `discrepancy_recorded` booked,
  the timestamp of an `insight_recorded` pointer whose source is the operator, or
  an ADR id `adr_created` booked; its `specification`, once set, is a file that
  exists (RP-11 ruling 2; the pilotage contract's § Rulings of 2026-12-17 and
  2026-12-18);
- a work package's number is used once, compared as a number so `WP-001` reuses
  `WP-01`'s, so an id is never reused (RO-5 ruling 6); each issue belongs to one
  package and each alias names one (rulings 2, 6);
- a work package names, by its `OUT-` id, an outcome `outcomes.json` holds and holds no issue or
  lane; a repair package names at least one issue, stores its lane and names no
  outcome (rulings 1 and 4);
- alteration and departure ids are unique within their package; a temporary
  departure has a clear-by condition and a permanent one none; a departure on a
  REQ names one `reqs.json` holds (the 2026-10-28 amendment);
- an order's number is used once, compared as a number (RP-12 ruling 43); its
  alias is unique within its package and never shaped as an order's or a
  package's id (rulings 43, 49); it sits in a package `work_packages.json`
  holds, `WO-` in a work package and `RO-` in a repair package (requirements
  model § 13.2).

- a repair REQ is held on a repair package `work_packages.json` holds and names
  a problem report that package carries; its `aligns_to` names a catalog REQ the
  store holds; any REQ's `supersedes` names another REQ the store holds, and a
  repair REQ's names a repair REQ (RP-12 rulings 31, 45, 50). The edge, coverage
  and BDD checks read catalog REQs only.

The replay (REQ-0024): every stored outcome and REQ is read against its last booked
form, its start as changed since by the catalog's own verbs: an edit, a specification
approval, a withdrawal. Its start is its admission or, for a repair REQ, its
`repair_req_started`. A record in any other form fails, naming the record, each field
that differs and the content the ledger holds, a `revision` raised by hand included, and
the step that brings it back: `gz catalog edit <id> --resume` where the store holds the form
the record's newest edit was booked on, `gz catalog approve <OUT-id> --resume` for an
unwritten `specification`, and otherwise restoring it by hand, a key the ledger does not hold
taken out.
An act `gz ledger correct` marks `discharged` still counts in that form, and a `void` one
does not; a stored record with no start on the ledger fails too, naming the verb that books
one. A start marked unverified is named by the `catalog-start` advisory on every run, which
never changes the exit code.

A booked record the store lacks is named with the resume that restores it, though a stored
`supersedes`, `aligns_to` or work package points at it. When several are
missing together, the resumes run in the order named restore them all, though they point at one
another (REQ-0023). An admission with an altered record beside a missing one is named with no
resume, since the resume would refuse; bring the altered record back first. The schemas are read
first. Where a file fails its schema, the replay alone runs beside that finding and reads each
booked record as the file holds it, so a record with a value of the wrong type, `"1"` for `1`,
a missing key or an extra one is still named with each field that differs. The resumes of `gz
catalog admit`, `req` and `edit` refuse until the file is corrected.

The lock's replay (REQ-0025): every booked edit is judged by what bound its record at the
edit's own row, by place on the ledger and never by timestamp or by what is bound now. An
edit of a bound REQ, of the `statement`, `modules` or `user_facing` of an outcome with a
bound member, or of a withdrawn outcome or any REQ in it fails, naming the edit, what locked
the record and the `gz ledger correct` call that voids it. An edit the lock allowed when it
was booked stays allowed, whatever binds the record later. An act `gz ledger correct` marks
`void` before the edit locked nothing, and a voided edit is not judged; a `discharged` act did
happen, so it still locks, and a discharged edit is still judged.

A catalog missing a file fails as a tree defect, never an empty store (GHI
#1067), and a reader of it is pointed at `uv run gz init`, whose repair mode
seeds each absent `data/catalog/` file.

The work-package events, `work_package_transitioned` and `work_package_changed`,
are read against the store: a package the ledger has booked must keep its record,
and so must a REQ the ledger names in a proof, a freeze baseline, a dispatch or an
unblock, so neither id is reused.

While the structure breaks a rule, the check still names every record that differs from the
ledger or that the store lacks; the edge, BDD, coverage and forward checks wait. Once the
structure holds, the edge checks (RO-3 tranche 3):

- `depends_on`: each entry is an outcome's `OUT-` id, `gate:<n>` for a gate
  `.gzkit/manifest.json` declares, or `external:<slug>` from `externals.json`,
  and the dependencies between outcomes are acyclic;
- `governed_by`: each id resolves to an ADR through the identity seam;
- `decided_by`: a REQ names a deciding ADR only when it is marked `significant`, and
  that ADR resolves through the identity seam; a significant REQ naming none yet is
  listed by the `catalog-asr` advisory, which never changes the exit code;
- `member_of`: each REQ names, by its `OUT-` id, an outcome `outcomes.json` holds;
- `derives_from`: each entry is a live FR of the PRD under the configured PRD
  directory (an FR whose heading is followed by `**Retired` is not live) or a
  section 7 attribute, named `NFR-<slug>` from its heading.

BDD alignment: a user-facing outcome names a feature file carrying its code as a
feature tag, and each BEHAVIOR REQ under it has a scenario tagged with its id in
that file and an `@covers` test. A REQ owes both once its newest proof
is SATISFIED, whatever counter it was booked at, and an outcome owes its feature file and every
member's proof once it is `verified` (requirements model decision 10). Until then
the `catalog-bdd` advisory lists what is missing, which never changes the exit code.

The coverage report lists the PRD needs no REQ derives from. It is advisory and
never changes the exit code.

The forward rule (RO-3 tranche 4) reads the ledger's events of the types
`delivery_events.json` lists, appended after its cutover, and refuses those that
name no REQ, outcome or work package as one finding, counted by type (exit 3). It
was advisory until RO-5 tranche 4 made it fail-closed (operator, 2026-10-28:
*"Fail-closed, legacy exempt (Recommended)"*). Observed on the
`requirements-catalog-forward-rule` negative control's fixture:

```text
❌ Validation failed with 1 error(s):

   → [catalog] data/catalog/delivery_events.json
    1 of 3 delivery events since 2026-01-01T00:00:00+00:00 name no REQ, outcome
or work package and no OBPI or ADR (task_started 1). A delivery event names its
REQ, its outcome or its work package (RO-3 ruling 4, fail-closed since RO-5
tranche 4; docs/governance/harbor-ro5-work-packages.md). Book the work under a
work package or a REQ, then re-run `uv run gz validate --catalog`.
    Field: delivery_events
```

An event names a REQ when any of its values carries a REQ id in either grammar,
an outcome when its `outcome` field holds a code `outcomes.json` holds, and a work
package when its `work_package` field holds an id `work_packages.json` holds; a
TASK id never names its REQ by spelling. An event that names none but carries an
OBPI or ADR id is frozen legacy work and passes. Events before the cutover are
never read. The freeze lock is held in two places: `gz catalog edit` refuses an edit of a
locked record, and this check judges every booked edit by the same lock.

**Usage:**

```bash
gz validate --catalog
```

**Observed output:**

```console
$ uv run gz validate --catalog
[advisory] catalog-coverage: 36 of 36 PRD needs have no deriving REQ: FR-001, FR-002, FR-003, FR-005, FR-005a, FR-005b, FR-006, FR-007, FR-008, FR-009, FR-010, FR-011, FR-012, FR-013, FR-014, FR-015, FR-016, FR-017, FR-018, FR-019, FR-020, FR-021, FR-022, FR-023, FR-024, FR-025, FR-026, FR-027, FR-028, FR-029, FR-030, FR-031, NFR-performance, NFR-determinism, NFR-explainability, NFR-accessibility
Validated: catalog

✓ All validations passed (1 scopes).
```

A work-package store breaking two rules, observed on a scratch project (one
work package naming an outcome the catalog lacks, two repair packages sharing
issue #1183):

```text
❌ Validation failed with 2 error(s):

   → [catalog] data/catalog/work_packages.json
    Issues #1183 appear more than once in data/catalog/work_packages.json. Each issue belongs to exactly one repair package (RO-5 ruling 2). The catalog's shape is ruled in docs/governance/harbor-ro3-requirements-store.md (The store), and its families in docs/governance/ieee/requirements-model.md (decision 8.3). Correct the file, then re-run `uv run gz validate --catalog`.
    Field: work_packages

   → [catalog] data/catalog/work_packages.json
    Work package WP-0001-resume (delivery) names outcome H9, which the catalog does not hold. RO-5 rulings 1, 2, 4 and 6 and the 2026-10-28 amendment rule its shape (docs/governance/harbor-ro5-work-packages.md). The catalog's shape is ruled in docs/governance/harbor-ro3-requirements-store.md (The store), and its families in docs/governance/ieee/requirements-model.md (decision 8.3). Correct the file, then re-run `uv run gz validate --catalog`.
    Field: work_packages
```

**Exit codes:**

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | The catalog matches its schemas, structure, edge and BDD alignment checks | — |
| 3 | A catalog file is missing, unparseable or off its schema, repeats a code or id, holds an outcome in a family the legend lacks, has an edge that does not resolve or a dependency cycle, a user-facing outcome out of BDD alignment, a work package off RO-5's rulings, a booked work package missing from the store, or an outcome or REQ that is not its last booked form | Correct the file the finding names, then re-run `gz validate --catalog` |

Runs in the default `gz check` pipeline as **Requirements catalog**.

**Related:** drydock RO-3 (`docs/governance/harbor-ro3-requirements-store.md`).

### `--router-tables`

Audits the six namespace-router skills authored under ADR-0.27.0 (`gz-workflow`,
`gz-governance`, `gz-quality`, `gz-project`, `gz-context`, `gz-manage`) plus any other
skill whose body carries a `| Intent | Skill |` intent-to-skill markdown table. Two
directional invariants:

1. **Routed slug resolves.** Every routed-skill cell (the slug wrapped in backticks in
   the right column of an intent table) must resolve to a real canonical skill at
   `.gzkit/skills/<slug>/SKILL.md`. Fail-closed (`router_tables` type, exit 3) — a
   router pointing at a non-existent skill is a structural break.
2. **Concrete skill is reachable.** Every concrete (non-router) canonical skill must be
   routed from at least one router. Advisory (`router_tables_coverage` type, exit 1) —
   surfaces coverage gaps without blocking `gz check`.

**Usage:**

```bash
gz validate --router-tables
```

**Exit codes:**

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Every routed slug resolves AND every concrete skill is router-reachable | — |
| 1 | One or more concrete skills are not routed (advisory) | Route the orphaned skill under the appropriate router, or accept the coverage gap |
| 3 | A router routes an intent to a slug with no canonical SKILL.md | Fix the routed slug typo, or author the missing skill before the router edits land |

**Related:** ADR-0.27.0 / OBPI-0.27.0-03 (router-tables validator).

### `--status-writer-coverage`

Discovers every writer of a frontmatter `status:` key under `src/gzkit/**` and
requires each to consult the single invariant monitor — or to carry a registered
reason naming its scope.

`ADR-0.31.0` § Decision item 4 declares *"A single invariant monitor. Every read
or write to the artifact graph passes through one monitor."* GHI #668 routed
every writer that existed at the time through that monitor and an independent
audit confirmed the result COHERENT — but the routing was enforced by
**convention**. Nothing discovered writers, so the next one could bypass the
monitor and silently reintroduce the GHI #348 terminal-clobber class. This scope
is that discovery (GHI #669).

**What counts as a writer.** A call to `_upsert_frontmatter_value` or
`rewrite_governed_keys_in_place` that reaches a `status:` scalar — either through
a literal `"status"` argument, or through a `rewrite_governed_keys_in_place` call
whose edits mapping is opaque. The opaque case is refused deliberately: the audit
cannot prove such a mapping excludes `status`, and assuming the benign reading of
an unprovable case is how a convention-only guard decays in the first place.

**What discharges the obligation.** Referencing any sanctioned monitor inside the
writing function:

| Monitor | Role |
|---|---|
| `obpi_status_write_refusal` | the monitor itself — returns refusal prose or `None` |
| `guarded_obpi_status_write` | wraps the monitor with the write |
| `_should_refuse_rewrite` | the reconcile path's **stricter** gate — enforces the whole `CANONICAL_TRANSITIONS` table, which subsumes the terminal rule |

Admitting the third is not a loophole: a superset of the monitor's refusals is a
stronger guarantee, not a weaker one.

**The register is a record, not an escape hatch.** A writer that legitimately
does not consult the monitor — because it builds content without writing, or
because it writes an ADR rather than an OBPI brief — is listed in
`_REGISTERED_WRITERS` with a reason that must state its **scope**. Scope is
exactly what was unrecorded in this audit's class of failure: GHI #607 shipped a
gate whose reach nobody had written down and broke an adopter's build for two
months. An empty reason is refused.

**Inert entries fail too.** An entry no live call site needs exits 3. GHI #727
found the sole `_DATACLASS_WAIVERS` entry exempting nothing, because its
staleness predicate asked *does this class still exist* rather than *does it
still need the exemption*. This scope asks the stronger question.

**Usage:**

```bash
gz validate --status-writer-coverage
```

**Exit codes:**

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Every `status:` writer consults the monitor or carries a live registered reason | — |
| 3 | A writer bypasses the monitor, a reason is empty, or a register entry is inert | Route the write through `guarded_obpi_status_write`; or consult `obpi_status_write_refusal` directly and supply your own consequence; or register the writer with a reason naming its scope in `src/gzkit/governance/trust_audits/status_writer_coverage.py` |

Enrolled in `gz check` as the **Status writer coverage** step. Its teeth are
proven by the `status-writer-coverage` live negative control, which plants a
bypassing writer the audit must go red on.

**Related:** ADR-0.31.0 Decision item 4 (the single-monitor thesis), GHI #348
(the clobber class), GHI #668 (the routing this makes mechanical), GHI #669.

### `--transcribed-adr-counts`

Refuse a transcribed ADR OBPI count in live governance prose.

An ADR's OBPI count is **computed** — `gz adr status` derives it from the ledger
and the briefs on disk. Typed into prose it becomes a Layer-3 value with no
reconciliation path, which `docs/governance/state-doctrine.md` forbids and
AGENTS.md § Architectural Boundaries 6 names outright. The filed instance:
`c5a2614db` folded a tenth OBPI into `ADR-0.35.0` and left three prose sites
reading `0/9` — one of them **authored five days later**, because it quoted the
campaign instead of the command. The stale figure propagated into a new artifact
by transcription.

The remedy is subtractive by operator ruling (2026-08-08): stop writing the
number down. This scope is the fence that keeps the subtraction from decaying
back into a convention.

**Scope is opt-in.** Only surfaces declared in
`data/transcribed_count_surfaces.json` are scanned. 135 files under `docs/`
carry an `N/M` figure and most are dated amendment records, audit forms, and
sealed briefs where the count is **correct as history** — the filed GHI's own
constraint is that *"a blanket sweep would falsify the archive."*

Two opt-outs exist for records inside a scanned surface:

| Opt-out | Use |
|---|---|
| `historical_sections` in the registry | A whole section that is a dated record (e.g. `Amendments`, `Archive`, `Rulings Register`). Matched as a substring of the heading, so ordinals and parentheticals are tolerated. Nested subsections inherit it. |
| `<!-- historical-count -->` on the line | A single dated line sitting inside an otherwise-live section. |

A count is flagged only when its line also names an ADR **and** a progress cue
(`landed`, `OBPI`, `IN_PROGRESS`, `Draft`, `Pending`, `Validated`, `Completed`)
sits within 24 characters of it. Identifier-embedded forms like `OBPI-02/03` are
brief ranges, not counts, and are excluded — an ADR must stay free to name its
own increments.

```bash
gz validate --transcribed-adr-counts
```

**Exit codes:**

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | No live surface transcribes an ADR OBPI count | — |
| 3 | A live count was found, or a declared surface does not exist | Delete the number and cite `uv run gz adr status <ADR-ID>`. If the line is a dated record, move it under a declared historical section or mark it `<!-- historical-count -->` — never rewrite a historical count to match today |

Enrolled in `gz check` as the **Transcribed ADR counts** step. Its teeth are
proven by the `transcribed-adr-counts` live negative control, which plants
**both** poles — a live claim the audit must catch and a historical one under a
declared section it must leave alone. A control planting only the violation
would pass equally well against an audit that flagged everything, which is the
blanket sweep the issue forbids.

**Related:** GHI #768, AGENTS.md § Architectural Boundaries 6,
`docs/governance/state-doctrine.md`, `gz validate --adr-status-fresh` (the
existing fail-closed precedent one surface over).

### `--req-kind-discipline`

Enforces the ADR-0.0.59 REQ kind discipline: every REQ in an OBPI brief's `## Acceptance
Criteria` must carry exactly one `[BEHAVIOR]`, `[SUPPORT]`, or `[STRUCTURAL-FENCE]` kind
tag, and each kind must satisfy its proof-channel requirement.

Rules enforced:

1. **Mixed-state fails closed** — a brief with some tagged and some untagged REQs exits 3.
   All-untagged legacy briefs pass (grandfathered mode).
2. **Per-kind proof-citation gaps fail closed:**
   - `[BEHAVIOR]` REQ without `tests/**` in the brief's `## Allowed Paths` → exit 3.
   - `[SUPPORT]` REQ without both a `gz validate --` scope reference and a ledger event
     keyword in the REQ text → exit 3. Citations naming a recognized concrete event type
     (e.g. `artifact_edited`) additionally enable closeout-time proof resolution; generic
     keyword citations stay green here but resolve unproven at closeout.
   - `[STRUCTURAL-FENCE]` REQ when the parent ADR has no `## Boundary Invariants` → exit 3.

**SUPPORT-channel proof semantics (ADR-0.0.69 / OBPI-0.0.69-01):**

The SUPPORT proof channel (`LEDGER_PLUS_VALIDATOR`) resolves a real per-REQ
`proof_status` instead of the former always-advisory placeholder. A SUPPORT REQ
proves only when **both** hold:

1. **Cited ledger event found** — the ledger contains an event of the type the
   REQ cites (e.g. `artifact_edited`).
2. **Cited validator exits 0** — the cited `gz validate --<scope>` dispatches
   in-process and reports no errors.

Either miss fail-closes to `unproven-support`; a cited scope that would re-enter
req-kind or closeout-proof resolution is not dispatched and resolves to
`unproven-recursion-fence`. The split is authoring-time vs closeout-time: this
validator (`--req-kind-discipline`) checks **citation shape** at authoring time
(a Draft brief whose cited events do not exist yet stays green); the resolved
proof status is consumed fail-closed at ADR closeout (the derived closeout-proof
view, OBPI-0.0.69-03).

**Usage:**

```bash
gz validate --req-kind-discipline
```

**Exit codes:**

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | All tagged REQs pass per-kind checks; or all briefs are all-untagged | — |
| 3 | Mixed-state brief or proof-citation gap | Add `[kind]` tags and citations per `.gzkit/rules/tests.md` § REQ Scope Discipline |

**STRUCTURAL-FENCE-channel proof semantics (ADR-0.0.69 / OBPI-0.0.69-02):**

The STRUCTURAL-FENCE proof channel (`PARENT_ADR_INVARIANT`) resolves a real per-REQ
`proof_status` instead of the former always-advisory `"grandfathered"` placeholder.
A STRUCTURAL-FENCE REQ proves only when the parent ADR carries a
`## Boundary Invariants` heading:

- **Anchor found** → `"pass"`.
- **Anchor absent** → `"unproven-fence"` (fail-close — never `"grandfathered"` or
  advisory). This applies whether or not a `project_root` is available at resolution
  time; absent anchor = unproven, always.

`"unproven-fence"` is a fail-closed status: it is NOT counted in `grandfathered_reqs`
(advisory-only REQs). Unlike `"advisory-support"` (legacy SUPPORT callers without
`project_root`), there is no advisory fallback for STRUCTURAL-FENCE.

**No bypass — by design (GHI #546).** Unlike `gz covers`, which carries
`--bypass-req-kind-discipline-once` for the completion flow, this validator has no
bypass flag. `gz validate --req-kind-discipline` is a read-only CI/check gate with
no ledger-write side effect, and is kept strict on purpose: a validator that can be
told to pass is no longer a validator. An operator who must unblock uses the
completion-flow escape hatch (`gz covers … --bypass-req-kind-discipline-once
--bypass-reason "…"`), which records an auditable `bypass_used` ledger event; the
pure check stays absolute. See `docs/governance/req-scope-discipline.md`
§ Emergency bypass.

**Related:** ADR-0.0.59 / OBPI-0.0.59-02 (req-kind-discipline validator).
See `docs/governance/req-scope-discipline.md` for the full three-kind taxonomy doctrine.

### `--ontology-purity`

Enforces the ADR-0.32.0 Harness-Purity Boundary Invariant (#4): the ontology's
`ownership:harness` axis admits only GovZero-universal object types. gzkit's own
product object types — `CliVerb`, `Validator`, `Skill`, `Chore` — are
`ownership:product` and must never appear in the harness subgraph.

The validator audits the total `OBJECT_TYPE_REGISTRY`
(`gzkit.ontology.model`) — the single seating list that classifies every
`ObjectType` on the two axes (`ownership` × `plane`). A product object type
seated at `ownership:harness` is a policy breach (exit 3).

**Usage:**

```bash
gz validate --ontology-purity
```

**Exit codes:**

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Every seated object type honors Harness purity | — |
| 3 | A product object type is classified `ownership:harness` | Reclassify the type to `ownership:product` in `OBJECT_TYPE_REGISTRY` |

**Related:** ADR-0.32.0 / OBPI-0.32.0-01 (ontology model and purity).

### `--brief-command-shape`

Enforces the OBPI-0.0.63-07 brief Verification contract: every fenced command in a
brief's `## Verification` block must be a single-program, shell-less invocation
(`shlex.split`-parseable argv with no `&&`, `||`, `|`, `;`, `$(...)`, or redirects).
Compound commands fail at authoring time so the mismatch with the shell-less pipeline
runtime (GHI #415, GHI #550) is caught before the verify stage.

Rules enforced:

1. **Compound commands fail closed** — any `## Verification` fenced command containing
   `&&`, `||`, `|`, `;`, `$(...)`, or shell redirects exits 3. Reports the offending brief
   and command with a "rewrite as separate single-program lines" message.
2. **Data operators exempt** — operators inside quoted arguments (e.g. `python -c "a | b"`)
   are not flagged; the BI-1 classifier (`brief_commands.is_shell_less_executable`) correctly
   distinguishes data from syntax.

**Usage:**

```bash
gz validate --brief-command-shape
```

**Exit codes:**

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | All Verification commands are single-program shell-less | — |
| 3 | One or more non-shell-less commands found | Rewrite as separate `uv run …` lines per authoring guidance in `.gzkit/templates/obpi.md` |

**Related:** ADR-0.0.63 / OBPI-0.0.63-07 (verify-stage-command-shape-gate). GHI #550.

### `--tautological-test-audit`

Enforces the ADR-0.0.59-04 tautological-test drift gate: the count of filesystem-shaped
operations co-occurring with assertions in `tests/**` must not exceed the baselined count
plus waived count. Fails closed (exit 3) when drift is detected.

**Drift gate formula:** `current_count > baseline_count + waived_count` → exit 3.

**Scope semantics:**

- Scanner walks all `.py` files under `tests/**` via AST.
- A _tautological test operation_ is a co-occurrence of a filesystem-shaped op
  (`open()`, `Path.read_text()`, `os.path.*`, etc.) and an assertion statement
  (`self.assert*` or bare `assert`) within the same function body.
- Baseline is persisted at `data/tautological_test_baseline.json`.
- Waivers are persisted at `data/tautological_test_waivers.json` (rationale-key indirection).
- The waivers file itself is unconditionally excluded from the scan (hardcoded
  self-exemption — the file that governs exemptions cannot be subject to the gate it governs).

**Usage:**

```bash
gz validate --tautological-test-audit
```

**Exit codes:**

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Current count ≤ baseline + waivers | — |
| 3 | Current count > baseline + waivers (drift detected) | Apply a disposition from the scan output, update baseline via the chore workflow, or add a waiver entry with rationale key |

**Waiver file (`data/tautological_test_waivers.json`):**

```json
{
  "default_rationale": {
    "my-rationale-key": "Explanation of why this file is exempt"
  },
  "file_waivers": {
    "tests/path/to/test_file.py": ["my-rationale-key"]
  }
}
```

Each entry in `file_waivers[file_path]` represents one waived operation for that file.

**Proposing dispositions:** The scanner emits one of four suggested dispositions per operation:

| Disposition | Meaning |
|-------------|---------|
| `convert` | Rewrite as a behavior test (inject state, assert on extracted value) |
| `replace-with-ledger` | Use ledger queries or `gz adr emit-receipt` instead of reading files |
| `fold-to-validator` | Delegate to `gz validate --<scope>` and assert exit code |
| `keep-as-fixture` | Legitimate fixture pattern in `setUp`/`tearDown` — no change needed |

**Related:** ADR-0.0.59-04 / OBPI-0.0.59-04 (decommission-tautological-tests chore).
See `.gzkit/chores/decommission-tautological-tests/CHORE.md` for the operator workflow.

### `--task-envelope-coherence`

Validates TASK attribution coherence across the three discovery channels and the optional `@advances` annotation (ADR-0.0.64 / OBPI-04; GHI #1318).
Fail-closed (exit 3) on four Heavy-fail signatures:

- **(a) Attribution drift** — worklog events (`artifact_edited`, `gate_checked`, etc.) emitted
  under an active TASK with no `task_id` field in the ledger.
- **(b) Subdivision skipped** — a completed OBPI has only `seq=01` TASKs across all REQs and no
  `req_atomic` exemption declared in brief frontmatter.
- **(c) Layer-drift** — different TASK IDs declared for the same OBPI across the frontmatter
  `tasks:` channel and the ledger `task_id` channel.
- **(d) obpi_id divergence** — a single `task_id` carries two different `obpi_id` spellings
  across its lifecycle events (e.g. the short `OBPI-<semver>-<item>` form written by a manual
  `gz task start` versus the full slug `gz obpi pipeline` records). A `task_id` maps to exactly
  one OBPI; emit the canonical full slug on every TASK event (GHI #653).

**`req_atomic` exemption:** REQs listed under `req_atomic: list[str]` in brief frontmatter are
exempt from signature (b). When `req_atomic` covers every REQ in the brief, the check suppresses
entirely for that OBPI. This is the sole mechanical bypass for signature (b) — no CLI flag, env
var, or config file can override it.

**Historical bootstrap boundary:** rows at or before `2026-05-30T14:44:00+00:00` are treated as
pre-enforcement recovery history for signatures (a)/(b)/(c). The validator does not rewrite ledger
history; it enforces those signatures prospectively after that epoch. Signature (d) instead
grandfathers two pre-existing divergent `task_id`s via a shrink-only set (the read-side walk was
hardened separately) and fail-closes on every other divergence.

```bash
gz validate --task-envelope-coherence
```

**Exit codes:** 0 = clean, 3 = policy breach (Heavy lane).

**Related:** ADR-0.0.64 / OBPI-0.0.64-04. Use `gz task envelope diagnose <OBPI-ID>` to inspect
per-channel TASK declarations when layer-drift blocks a closeout.

### `--sensitivity`

Enforces the ADR-0.0.22 security-sensitivity invariant. Reads `data/security_surfaces.json` (the canonical glob-to-category registry) and walks every OBPI brief's `## ALLOWED PATHS` block. Any intersection between a brief's allowlist and the registry forces `sensitivity: security` (the auto-detect floor); frontmatter MAY escalate to `sensitivity: security` when paths don't trigger detection, but MAY NOT declare a value below the detected floor (escalate-not-escape). Fail-closed when the registry is missing, malformed, or schema-invalid.

```bash
# Audit every brief against the registry
gz validate --sensitivity

# Machine-readable per-brief records
gz validate --sensitivity --json

# Predict classification for an ad-hoc path list (no artifact mutation)
gz validate --sensitivity --explain "src/gzkit/ledger.py,tests/governance/**"
```

`--explain ALLOWED_PATHS_LIST` is the predictive sub-form (the 2am-operator pressure-relief valve): pass a comma- or newline-separated path list and the validator prints the predicted `detected_sensitivity` plus matching category labels without reading the on-disk brief tree. This is prediction, not bypass — the runtime validator still fails closed on actual escape attempts.

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Clean tree (auto-detect floor may have fired without escape) | — |
| 3 | Escape attempt (brief declares less than detected) **or** registry missing/malformed | Set `sensitivity: security` in frontmatter, drop the lower-priority declaration, or restore `data/security_surfaces.json` |

Included in `gz validate --audits` and `gz check` aggregate passes — sensitivity drift cannot silently land alongside other governance work.

### `--complexity-doctrine-links`

Enforces the ADR-0.0.27 citation contract: every citation in cluster ADRs (0.0.27 / 0.0.28 / 0.0.29 / 0.0.30) plus `.gzkit/rules/complexity-doctrine.md` and any document under `docs/governance/complexity/` must resolve. The validator parses each citation via the canonical `parse_citation` surface (OBPI-0.0.27-05) and asserts: (a) the cited distilled-characteristics file exists, (b) the section anchor resolves to a heading in that file, and (c) the cited `corpus_revision` is portable against the most recent distilled-characteristics document's frontmatter (default supported window: 2 revisions). Closes the 2am-Scenario-2 failure mode — an operator following an advisor diagnosis cannot silently land on a missing or stale artifact.

A line is treated as a citation candidate only when it carries both the section marker `§` and the canonical `(corpus revision` token. Bare path mentions in prose, allowed-path lists, code-fences, and ADR `§ <heading-name>` cross-references are not flagged.

```bash
# Audit every citation in the cluster
gz validate --complexity-doctrine-links
```

**Speculative-citation marker.** When a citing ADR forward-references a planned-but-unlanded distillation (rare; reserved for cluster-internal coordination), prefix the citation line with the HTML-comment marker on the line above:

```markdown
<!-- gz-validate-skip: complexity-doctrine-links -->
docs/governance/complexity/distilled-characteristics-2027-01-15.md § new-metric (corpus revision 2)
```

The marker is a per-citation escape, not a global allowlist. Use only when the parent ADR's amendment ceremony explicitly tracks the unlanded reference.

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Every citation resolves (file + anchor + portable revision) | — |
| 3 | Missing file, unresolved anchor, non-portable revision, or malformed canonical form | Re-author the citation against the current distilled-characteristics document, or amend the citing ADR through `ADR-pool.doctrine-amendment-protocol` |

Included in `gz check` (step "Complexity-doctrine links") and runnable as `gz validate --complexity-doctrine-links` directly. Pre-commit / pre-merge gates fire automatically.

### `--complexity-thresholds`

Enforces the ADR-0.0.28 complexity-thresholds rule body shape. Loads `.gzkit/rules/complexity-thresholds.json` via OBPI-0.0.28-02's `load_threshold_table`, which fail-closes (Pydantic `ValidationError`) on: missing `block` band per metric, percentile outside the canonical `{50, 75, 90, 95, 99}` enum, trigger-semantic outside `{block, warn, advise}`, missing percentile + absolute pairing, or unparseable citation tuple. The validator also asserts every canonical metric (the twelve metrics from `gzkit.complexity.measurement.CANONICAL_METRICS`) has at least one band in the loaded table. When the rule body declares the `## Bootstrap absolutes` carve-out section, the validator emits a `complexity_thresholds_bootstrap_mode` warning to operator-facing diagnostic — informational, non-policy-breach — naming the GHIs (#404, #405) that track resolution of the underlying upstream defects.

```bash
# Audit the threshold table is well-formed
gz validate --complexity-thresholds
```

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | Rule body parses; every canonical metric has at least one band; citation tuple round-trips | — |
| 3 | Loader fail (missing block band, off-enum percentile, malformed citation, etc.) or canonical metric coverage gap | Re-author the rule body to match the schema; consult ADR-0.0.28 § Threshold table shape for the worked example |

Included in `gz check` (step "Complexity-thresholds") and runnable as `gz validate --complexity-thresholds` directly. The bootstrap-mode warning surfaces in operator output but does not fail the build — the carve-out is one-shot, named per metric in the rule body, and exempts portability checks against bootstrap rows until the upstream defect resolves.

## Scopes Reference

The following table lists every scope in `VALIDATOR_REGISTRY`
(`src/gzkit/commands/validate_cmd.py`), which is the authority for each
scope's tier; `tests/governance/test_validate_scopes_reference.py` fails when
a scope has no row or a row's tier disagrees (GHI #1117). Scopes marked **yes** run when no
flag is supplied; the rest are opt-in, and `gz check` runs some opt-in scopes
as steps of their own. Each scope can be invoked individually for focused verification or as
part of `gz validate --audits` / `gz check` aggregate passes.

| Scope flag | Default? | Purpose |
|------------|----------|---------|
| `--how-coverage` | yes | The `gz-how` guide catalogues every live skill, names only real ones, and its flow links resolve |
| `--pending-renames` | yes | No ledger event waits on a bare-to-slug rename `gz migrate-semver` would append; exit 3 lists each pending pair (GHI #1118) |
| `--manifest` | yes | Validate `.gzkit/manifest.json` against the manifest schema |
| `--documents` | yes | Validate governance docs (PRDs, constitutions, ADRs); OBPI briefs are owned by `--briefs` |
| `--surfaces` | yes | Validate control-surface existence, frontmatter shape, and canonical sync parity |
| `--ledger` | yes | Validate ledger integrity (event ordering, payload schema, append-only invariant) |
| `--instructions` | yes | Validate agent-instruction surfaces (`AGENTS.md`, `CLAUDE.md`, hooks) |
| `--briefs` | yes | Validate OBPI briefs with lifecycle-aware authored/completed gates |
| `--personas` | yes | Validate persona files in `.gzkit/personas/` |
| `--interviews` | opt-in | Verify ADRs with OBPIs have interview-transcript artifacts |
| `--decomposition` | opt-in | Validate ADR decomposition scorecards and checklist-to-brief alignment |
| `--requirements` | opt-in | Flag OBPI briefs whose `## REQUIREMENTS` sections lack REQ-ID identifiers |
| `--commit-trailers` | yes | Flag HEAD commits touching `src/` or `tests/` without a `Task:` trailer |
| `--frontmatter` | yes | Validate the four governed frontmatter fields against the ledger graph (exits 3 on drift) |
| `--taxonomy` | yes | Enforce ADR `kind`/`semver`/id-prefix consistency (ADR-0.0.17) |
| `--chores-layout` | opt-in | Forbid `CHORE.md` / `acceptance.json` outside the canonical chore roots |
| `--unscoped-rules` | opt-in | Flag agent rules with `paths: "**"` or missing `paths:` outside `AGENTS.md` (ADR-0.0.20) |
| `--version` | yes | Validate version consistency across all version-bearing locations (`pyproject.toml`, `__init__.py`, README badge) |
| `--type-ignores` | opt-in | Fail on `# type: ignore[<code>]` under `src/` (ty does not honor the bracketed-code form — see GHI #197) |
| `--cli-alignment` | opt-in | Every `gz <verb>` reference in operator docs / features / skills / chore docs / rules / root `AGENTS.md` must resolve to a registered parser verb |
| `--event-handlers` | opt-in | Every ledger event type must be claimed by a graph handler |
| `--event-schemas` | opt-in | Every event type emitted by a `ledger_events.py` factory or an `events.py` typed model must have a paired `src/gzkit/schemas/ledger.json` entry, and no schema entry may be stale (GHI #581) |
| `--producer-fields` | opt-in | Every field a ledger producer writes must be declared by BOTH `schemas/ledger.json` and the typed union. Complements the committed-row parity fence, which is green while a producer that has never fired writes undeclared keys — the shape that let `_book_aborted_exit` write `aborted`/`error` undeclared (GHI #877) |
| `--validator-fields` | opt-in | Every validator `info.get(field)` lookup must have a matching graph writer |
| `--authorship` | opt-in | Fail closed when the author or committer address a commit would stamp, read through `git var`, violates `authorship.required_email_suffix` in `.gzkit.json`. Inside the pre-commit hook git exports `--author` and an amended commit's author, so both count there; a standalone run judges the environment and config only. A commit made without the hook (cherry-pick, rebase, a hand-pushed ref) is not judged (GHI #1340). No-op when no policy is declared, so adopters inherit no identity rule (GHI #725). The same block's `attestor_handle` is the handle an omitted `--attestor` records (GHI #1036); this scope does not read it |
| `--utf8-prefix` | opt-in | Forbid the `PYTHONUTF8=1`-as-`uv-run-gz`-prefix anti-pattern in docs / skills / features (GHI #275) |
| `--line-endings` | opt-in | Fail closed on CRLF line endings in tracked text surfaces, or a `.gitattributes` missing the `* text=auto eol=lf` LF-normalization rule (GHI #570) |
| `--test-tiers` | opt-in | Forbid a third test tier under `tests/` (`integration`, `e2e`, `slow`, `bdd`) — runner boundary is the gate |
| `--pydantic-models` | opt-in | Governance classes use Pydantic `BaseModel` + `ConfigDict`, not `@dataclass` |
| `--class-size` | opt-in | Classes under `src/gzkit/` ≤300 lines unless explicitly waived |
| `--version-release` | opt-in | `pyproject.toml` version has a matching `vX.Y.Z` git tag |
| `--pool-adr-isolation` | opt-in | Pool ADRs never receive runtime-track lifecycle / gate events |
| `--pool-interview` | opt-in | Every `docs/design/adr/pool/*-interview.json` record must satisfy the same answers schema `gz interview adr --from` enforces — key membership and per-question validators are delegated to `answer_payload_problems`, the function the CLI loader itself calls, so the two readers cannot drift. Adds the pool-artifact obligations on top: `ADR-pool.<slug>` id, filename slug agreeing with the id slug, literal `semver: pool`, string-valued answers, and a filled required set. A record that cannot be read is a finding, never a skip (GHI #719) |
| `--behave-req-tags` | opt-in | Heavy-lane / Completed OBPI REQs have matching `@REQ-X.Y.Z-NN-MM` scenario tags under `features/` (GHI #323 lifecycle scope) |
| `--skill-alignment` | opt-in | Every CLI verb has a wielding skill (Tool / Skill / Runbook Alignment Invariant 1) |
| `--advisory-scorecard` | opt-in | Every `.gzkit/rules/*` file appears in the advisory-rules-audit scorecard |
| `--complexity-doctrine-links` | opt-in | ADR-0.0.27 complexity-doctrine citation link integrity (closes 2am-Scenario-2) |
| `--complexity-thresholds` | opt-in | ADR-0.0.28 complexity-thresholds rule body shape + canonical-metric coverage |
| `--reconcile-freshness` | opt-in | Flag if no reconcile event has fired since HEAD (24-hour grace window) |
| `--insights-shape` | opt-in | Validate `.gzkit/insights/agent-insights.jsonl` records against the canonical `InsightRecord` schema (GHI #358) |
| `--instructions-files-budget` | opt-in | AGENTS.md / CLAUDE.md / `.claude/rules/*.md` are measured against the per-file char budgets in `data/instructions_files_budget.json` (GHI #373), and every surface an agent loads is measured against its total there (`totals`: rules, skill descriptions of the skills that load, agent definitions, nested `AGENTS.md`, personas; and the MX banner against `injected_hook_text`; GHI #1249). Each total is printed on every run, as a plain line within budget; an unparseable skill frontmatter is reported, never raised. The session-start orientation reads `injected_hook_text` and checks its own size at render; an overrun is reported to stderr with its distance and the `/gz-context-diet` pointer, and is **advisory — never fail-closed — until 1.0** (operator ruling 2026-08-17; the budget values still bind as the reporting threshold, and the stay lifts when `ADR-0.35.0` § Decision 3 supplies the mechanism that makes an over-budget surface fixable). Also runs the surface-delivery witness: every rendered `##` section must carry a survival rank in `data/agents_md_survival_declaration.json` (fail-closed), and the rendered surface's byte distance from each consuming vendor's delivery cap in `data/vendor-manifest.json` is reported to stderr (warning only — never fail-closed, so the core stays decoupled from the adapter limit; GHI #712) |
| `--agents-md-map-conformance` | opt-in | AGENTS.md template + rendered shape conformance: four criteria (paragraph <=5 lines or binding-bullet marker; no prohibited subsection titles; relative links resolve with anchors; rendered AGENTS.md within budget). Tables and code fences exempt from criterion (a). The first three criteria hard-reject at exit 3 with a `/gz-context-diet` remediation pointer; the budget criterion (d) is **advisory — reported to stderr, never fail-closed — until 1.0** under the same 2026-08-17 stay as `--instructions-files-budget` (ADR-0.0.54 / OBPI-0.0.54-03) |
| `--adr-status-fresh` | opt-in | `docs/governance/GovZero/adr-status.md` must agree with on-disk ADR canon (GHI #322) |
| `--obpi-lifecycle-coherence` | opt-in | every `obpi_created` must be terminal, parked, completed, or hold a resolvable parent ADR (GHI #584) |
| `--red-parity` | opt-in | Every BEHAVIOR REQ in a heavy-lane brief completed at or after the `2026-07-09T12:00:00Z` cutover must carry a `red_receipt_emitted` witness whose `failure_class` is not `none`. `@covers` parity proves a REQ has a covering test; it never proves that test can fail. A `failure_class` of `none` means the covering test passed against the base tree with the production hunks withheld — it cannot fail, which is the `AGENTS.md` § DO IT RIGHT Rule 6 defect. A valid executed acceptance proof with at least one killed mutation control also satisfies the gate, because each control makes the covering tests fail on an assertion (GHI #1094); it never erases a `none` finding. Recovery: `uv run gz arb red --req <REQ> --obpi <OBPI>` (GHI #642), or, once the production change has landed, `uv run gz obpi acceptance <OBPI> prove --spec <controls.json>` |
| `--adversarial-validation` | opt-in | Step-4b adversary verdicts must be durably captured. Two invariants: every heavy-lane completion receipt emitted at or after the `2026-07-09T09:00:00Z` cutover carries a paired `adversarial_validation` ledger event (and a `refuted` verdict carries a resolution); and every terminal heavy-lane brief carries a `### Step 4b — Independent Adversarial Validation` section, unless named in the closed `data/adversarial_validation_grandfather.json` snapshot. Pre-cutover receipts are out of scope — the gate did not exist, and back-dating a verdict is the fabrication this gate prevents (GHI #643 / #676) |
| `--session-green-gate` | opt-in | `.pre-commit-config.yaml` must declare a `stages: [pre-push]` hook running `gz check`; exits 3 when absent, unparseable, or missing — fail-closed floor (ADR-0.0.68 / OBPI-0.0.68-02). Outside CI it also checks that every hook type in `default_install_hook_types` (plus `pre-push`) is installed: a missing `prepare-commit-msg` or `post-commit` hook is advisory, and any other missing type exits 3 (GHI #851). A delivered `post-commit` also needs the commit-locus recorder at `post-commit.legacy`, installed by `gz init` or `uv run -m gzkit.hooks.commit_ledger --install` (GHI #1092) |
| `--orientation-freshness` | opt-in | The SessionStart orientation hook + script must remain wired (GHI #341) |
| `--brief-headings` | opt-in | OBPI brief evidence sections must be H3, not H2 (GHI #238) |
| `--brief-cross-references` | opt-in | Bare `OBPI-X.Y.Z-NN` / `ADR-X.Y.Z` identifiers in briefs must resolve to on-disk artifacts (GHI #436) |
| `--brief-demo-section` | opt-in | Heavy-lane CLI-shipping briefs must carry a `## Demo` H2 section so the closeout walkthrough does not fall back to `--help` (GHI #431) |
| `--sensitivity` | yes | ADR-0.0.22 sensitivity-binding (auto-detect floor; escalate-not-escape against `data/security_surfaces.json`) |
| `--absorption-duplicates` | opt-in | Same opsdev source path across parent ADRs needs `paired_with:` frontmatter waiver (GHI #376) |
| `--orphaned-implementation` | opt-in | Non-completed OBPI with lock-claim + force-release + allowed-path edits and no `obpi_completion_*` is a silent broken state (GHI #438) |
| `--evaluation-justify-binding` | opt-in | Fail-closed gate: `gz-justify` artifact required when evaluation scores are low (ADR-0.0.26) |
| `--intrinsic-attestation` | opt-in | Validate `intrinsic-complexity-attestation` ledger events against canonical schema (OBPI-0.0.29-07) |
| `--advisor-proof-binding` | opt-in | Verdict <-> proof binding audit across fixtures, ledger-cited diagnoses, and JSON Schema (OBPI-0.0.29-08) |
| `--lock-exchange-coupling` | opt-in | Ledger-replay audit: every post-OBPI-02 obpi_lock_released event must carry a valid handoff_path (ADR-0.0.41) |
| `--closeout-proof` | opt-in | Derived closeout-proof view: recomputes per-REQ proof over three live channels (BEHAVIOR/SUPPORT/STRUCTURAL-FENCE) for in-closeout ADRs; exit 3 on any unproven REQ (ADR-0.0.69 / OBPI-0.0.69-03) |
| `--okf-conformance` | opt-in | OKF generated-bundle-only conformance: every concept doc has parseable frontmatter + non-empty `type`, reserved `index.md`/`log.md` parse; recognizes bundles structurally (reserved files + `type`), never by folder name; never gates authored source docs; exit 3 names the offending file/field (ADR-0.30.0 / OBPI-0.30.0-03) |
| `--deprecated-verb-prescription` | opt-in | Governed surfaces (rules, skills, runbooks, AGENTS.md/CLAUDE.md) must not prescribe a `gz` verb the CLI announces as deprecated; the inverse of tool-skill-runbook-alignment Invariant 2. Vendor mirrors and historical record are not scanned; a `deprecated-verb-ok` line marker exempts documentation of the deprecation. Exit 3 names file, line, verb, successor (GHI #705) |
| `--distribution` | opt-in | T0 static distribution audit: ON\_DISK\_NOT\_INCLUDED / BASELINE\_NOT\_ON\_DISK / ON\_DISK\_NOT\_BASELINE drift classes (ADR-0.0.32-07) |
| `--receipt-shape` | opt-in | Fail-closed on post-cutoff `obpi_receipt_emitted` events with deprecated shapes (optional attestation, unprefixed completion, agent: attestor); pre-cutoff receipts can be waivered via `data/historical_self_close_waivers.json` (ADR-0.0.36, OBPI-0.0.36-03) |
| `--bullet-retention` | opt-in | Tier-scoped retention for every Mechanical/Promotable bullet in advisory-rules-audit.md: invariant-tier verbatim in per-turn surface; compressible-tier witnessed by a valid advisor-QC receipt + attestation (ADR-0.0.33-01; tier-scoped amendment OBPI-0.0.37-25) |
| `--surface-fidelity` | opt-in | Composite: run the three live surface-fidelity invariants in declared order; exit code is the worst of the three (ADR-0.0.33-05) |
| `--req-kind-discipline` | opt-in | Fail closed (exit 3) on OBPI briefs with mixed-state [kind] tags or per-kind proof-citation gaps (ADR-0.0.59-02) |
| `--status-writer-coverage` | opt-in | Fail closed (exit 3) when a function under `src/gzkit/**` writes a frontmatter `status:` key without consulting the single invariant monitor and without a registered reason; also refuses inert register entries (ADR-0.31.0 Decision item 4, GHI #669) |
| `--transcribed-adr-counts` | opt-in | Fail closed (exit 3) when a surface declared live in `data/transcribed_count_surfaces.json` states an ADR's OBPI count as a number; dated records opt out by section or inline marker (GHI #768) |
| `--brief-command-shape` | opt-in | Fail closed (exit 3) when a brief Verification block contains non-shell-less commands (OBPI-0.0.63-07, GHI #550) |
| `--tautological-test-audit` | opt-in | Fail closed (exit 3) when tautological-test count exceeds baseline + waivers; `current > baseline + W` → exit 3; waivers at `data/tautological_test_waivers.json` (OBPI-0.0.59-04) |
| `--task-envelope-coherence` | opt-in | Fail closed (exit 3) on TASK attribution drift: worklog without task_id, all-seq=01 without req_atomic, layer-drift across channels, or obpi_id divergence on one task_id (ADR-0.0.64 / OBPI-04, GHI #653) |
| `--brief-reconcile` | opt-in | Check the OBPI brief corpus against project shape across five drift dimensions (frontmatter coherence, lane mismatch, unreplaced scaffold defaults, and more) (ADR-0.0.37) |
| `--brief-size` | opt-in | Every live OBPI brief is inside its declared size bounds on REQs, requirements, allowed paths, contract bytes and total bytes (GHI #1196) |
| `--mx-hardening` | opt-in | No MX session is dangling or over max-open; a session past its lease and its advisory debt are announced (GHI #1257) |
| `--id-seam` | opt-in | No id grammar or spelling-derived parent outside the identity seam beyond its shrink-only baseline, and every cited id resolves (drydock RO-2) |
| `--identifier-kinds` | opt-in | The requirements model § 13.2's table of kinds agrees with the identifier module's classes: kinds, forms and minimum widths (RP-0002) |
| `--one-home-terms` | opt-in | No units-of-work term or identifier grammar is defined outside the requirements model § 13 beyond the shrink-only baseline (RP-0002) |
| `--astral-discipline` | opt-in | Each fact declared once where uv, Ruff and ty read it: no restated Python version, unchecked lock, tool outside the lock or unregistered non-Astral tool beyond the shrink-only baseline (drydock RO-9) |
| `--complexity-ceiling` | opt-in | The shipped code's largest function, each module mean and the weighted overall mean are at or under Ruff's `max-complexity`, measured by Lizard with no function unmeasured (RO-9 tranche 4, GHI #1183) |
| `--catalog` | opt-in | The requirements catalog under `data/catalog/` matches its schemas, structure, edge and BDD alignment checks (drydock RO-3) |
| `--brief-structure` | opt-in | Every live OBPI brief carries valid structured frontmatter (`allowlist`, `reqs`, `verification`) instead of falling back to `LegacyBriefShape` |
| `--changelog` | opt-in | Hermetic structural audit of `CHANGELOG.md` against `.gzkit/templates/changelog.md`: version headers and section headings (GHI #685) |
| `--config-registry` | opt-in | Every top-level registry under `data/` is declared, with an owner and a loader (GHI #929) |
| `--corpus-retirement-witness` | yes | A corpus entry that retires or supersedes another has a Layer-2 ledger witness naming it |
| `--doc-code-citations` | yes | Prose under `docs/governance/**` cites only `src/gzkit/` modules that exist (GHI #1083) |
| `--doc-surface-parity` | opt-in | No `.md` file exists under the decommissioned `docs/user/commands/`; `docs/user/manpages/` is canonical (GHI #418) |
| `--exemption-controls` | opt-in | Inventory of gate exemptions and whether a negative control exercises each one, not only the refusal half, via `@enforces` `exempts` (GHI #797) |
| `--fidelity-presence` | opt-in | Every non-pool ADR carries a parseable `## Fidelity Assertions` block (ADR-0.0.73 / OBPI-0.0.73-08) |
| `--gate-callers` | opt-in | Inventory of gates nothing calls, so an uncalled gate is disclosed rather than read as a green run (GHI #785) |
| `--gate-enrollment` | opt-in | Inventory of validate scopes no enforcement claim names, so a gate with no registered control is disclosed rather than read as a green run (GHI #1155) |
| `--invariant-coherence` | yes | Committed `AGENTS.md` is byte-identical to the playback of its committed rendition; exit 3 on drift (ADR-0.0.37) |
| `--invariant-witness` | yes | Every constitutional invariant's `structural_witness` names a command this CLI registers |
| `--kind-invariance` | opt-in | Every `kind: foundation` ADR carries a substantive `## Why foundation tier?` section |
| `--ontology-purity` | opt-in | The ontology's `ownership:harness` axis admits only GovZero-universal object types (ADR-0.32.0 Boundary Invariant #4) |
| `--persona-witness` | opt-in | Every canonical ADR carries an authored `## Persona` section |
| `--pointer-anchors` | opt-in | Every `> See [path#anchor]` pointer in the per-turn surfaces resolves to a matching `lifted-from` destination (ADR-0.0.33 Invariant 3) |
| `--population-controls` | opt-in | Inventory of population declarations, shrink-only; the counterpart of `--exemption-controls` (GHI #1007) |
| `--qc-binding` | opt-in | Flags a bound QC step that passes its own negative-control fixture or shows a theater signature (ADR-0.0.73 / OBPI-0.0.73-02) |
| `--rendition-floor-coherence` | opt-in | Every committed rendition carries each invariant-tier corpus entry of its surface verbatim |
| `--rendition-freshness` | opt-in | The corpus for a surface still matches the committed rendition it was attested against (content fingerprint) |
| `--rendition-lineage` | opt-in | A committed rendition's `corpus-owned` sections still derive from the effective corpus |
| `--router-tables` | opt-in | Intent-to-skill tables in namespace-router skills name only real skills (exit 3); a concrete skill no router reaches is reported advisory (exit 1) (ADR-0.27.0) |
| `--rule-version-markers` | yes | Every canonical rule under `.gzkit/rules/` carries its body-level `<!-- rule-version: X.Y.Z -->` marker |
| `--setpoint-coherence` | opt-in | Every routed `(content_type, vendor)` pair in `data/vendor-manifest.json` declares a legal compression setpoint |
| `--surface-weight` | opt-in | The per-turn surface corpus does not grow past the floor in `data/surface_weight_floor.json` (ADR-0.0.33 Invariant 2) |
| `--vendor-manifest` | opt-in | `data/vendor-manifest.json` validates against its schema and every routed content type maps to a vendor mirror |
| `--waiver-ratchet` | opt-in | Every waiver, grandfather or baseline surface that gates a `gz check` step carries exactly one honesty mechanism (ADR-0.0.73 / OBPI-0.0.73-09) |
| `--wheel-path-literals` | yes | Wheel-shipped instruction text names no path only its authoring environment can resolve (GHI #900) |
| `--model-class-only` | yes | Rule, skill and agent canon name Claude models by class, never by a versioned ID (GHI #1284) |
| `--size-limit-citations` | yes | Live surfaces cite the threshold table for function and module size, never a number (GHI #1366, #1370, #1367) |
| `--dependency-currency-citations` | yes | A live surface cites the dependency-currency chore, never a dependency age as a grade (GHI #1368, #1370) |
| `--tidy-verdict-citations` | yes | No live sentence says gz tidy's exit status ignores its findings (GHI #1373, #1370) |
| `--moved-fact-citations` | yes | No live sentence restates a fact the 2026-09-17 AGENTS.md rewrite moved or dropped (GHI #1374, #1370) |
| `--agents-md-numbering-citations` | yes | No live surface cites AGENTS.md numbering the 2026-09-17 rewrite dropped (GHI #1375, #1370) |
| `--campaign-credit-citations` | yes | No live surface credits root AGENTS.md with naming or ruling the campaign (GHI #1376, #1370) |
| `--harness-session-single-source` | yes | gzkit's source reads the harness identity and session variables only in lock_manager (GHI #1360, #1370) |
| `--related-skill-citations` | yes | Every skill a Related Skills section names is a live skill (GHI #1381, #1370) |
| `--canon-relative-links` | yes | Every relative link in canonical skills, rules, chores, personas and agents resolves (GHI #1379, #1370) |
| `--mode-contract-accepted` | yes | Each Accepted cell of RP-12's § Mode Contract is the one its row's red point derives from the ledger; pinned, never demoted (RP-12 ruling 275) |
| `--hexagon-dependencies` | yes | The package holds to the hexagon's dependency rules read from the package map; today's findings in a shrink-only baseline (RP-15 tranche 6) |
| `--hexagon-tests` | yes | Every test module covering a hexagon region holds to fakes only, given/when/then labels and `@covers`; today's findings in a shrink-only baseline (RP-7) |
| `--audits` | opt-in | Run all four trust-doctrine pattern audits in one pass |

The `--allowlist-only` flag is a sub-modifier for `--unscoped-rules` —
it lists current allow-list entries and exits 0 without running the
full audit.

## Exit Codes

Follows the CLI doctrine 4-code map:

| Code | Meaning | Recovery |
|------|---------|----------|
| 0 | All artifacts valid | — |
| 1 | User/config error or non-frontmatter validation error | Fix invocation or address reported errors |
| 2 | System/IO error | Check filesystem and retry |
| 3 | Frontmatter-ledger policy breach (drift) | Run `gz validate --frontmatter --explain <ADR>` then the suggested recovery command |

**Inside the MX hangar or safe mode** (`.gzkit/mx.json` present), a scope below the
`gate5_invariants` floor is advisory: its findings do not set the exit code. They are
announced, never dropped. Each demoted scope that found something prints the
`[MX advisory]` notice and its findings to stderr, so `--json` output on stdout stays
parseable:

```console
[MX advisory] guard 'id_seam' reported a violation and was demoted to advisory by the open Maintenance Hangar marker (.gzkit/mx.json). It is NOT waived -- `gz mx exit` re-runs every guard at full strength.
  src/gzkit/models/catalog.py::Req::REQ: 1 REQ id-grammar site(s) outside the identity seam that data/id_seam_baseline.json does not hold. ...
```

`gz mx exit` re-runs every guard at full strength.
