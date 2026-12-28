<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# Governance Runbook (gzkit)

**Purpose:** Operator procedures for executing GovZero workflows in gzkit: ADR/OBPI lifecycle work, reconciliation, closeout, audit, and parity maintenance.

**Version:** GovZero v6 extraction surface
**Scope:** Governance operations in this repository
**Companion:** [Operator Runbook](../user/runbook.md) (daily execution loop)

This document is procedural ("how to"), not policy ("what the rules are"). Canonical policy remains in `docs/governance/GovZero/**`.

---

## Governance Quick Reference

### Status and health

```bash
uv run gz status --table
uv run gz adr status ADR-<X.Y.Z> --json
uv run gz adr report
uv run gz state --json
uv run gz adr audit-check ADR-<X.Y.Z>
uv run gz adr fidelity ADR-<X.Y.Z>   # bound gate; closeout + audit invoke it (ADR-0.0.73)
uv run gz adr covers-check ADR-<X.Y.Z>
uv run gz closeout ADR-<X.Y.Z> --dry-run
uv run gz obpi status OBPI-<X.Y.Z-NN-slug>
uv run gz roles
uv run gz personas list               # List agent personas
uv run gz personas list --json         # List personas as JSON
```

### Lifecycle execution

```bash
uv run gz init                        # Initialize governance scaffolding
uv run gz upgrade                     # Surface-only refresh from installed wheel (no manifest mutation)
uv run gz prd <name>                  # Create Product Requirements Document
uv run gz constitute <name>           # Create constitution artifact
uv run gz plan create <name> --kind feature --semver X.Y.Z  # Create an ADR
uv run gz plan audit OBPI-<X.Y.Z-NN-slug> # Structural prereq check for plan alignment
uv run gz specify                     # Create implementation brief (OBPI)
uv run gz obpi pipeline OBPI-<X.Y.Z-NN-slug>  # Execute OBPI pipeline
uv run gz obpi dispatch OBPI-<X.Y.Z-NN-slug> --role <Role> --model <tier>  # Record a Stage-2 dispatch (credit is never inferred)
uv run gz obpi audit OBPI-<X.Y.Z-NN-slug> # Gather evidence and record in audit ledger
uv run gz obpi sync OBPI-<X.Y.Z-NN-slug> # Fail-closed reconciliation
uv run gz obpi brief-drift OBPI-<X.Y.Z-NN-slug> # Reconcile brief content vs project (5 drift dimensions)
uv run gz ontology sense                  # Image the current governance shape (read-only sonar; STRUCTURAL seams)
uv run gz ontology trace <ID>             # Walk one node's vertical lineage + lateral proof + edge provenance (read-only)
uv run gz ontology resense                # Diff the shape vs the last sweep — the airlock re-sense gate (read-only)
uv run gz ontology seams                  # Fast contacts-only STRUCTURAL seam check (read-only)
uv run gz ontology reach <ID>             # One node's downstream blast-radius / transitive dependents (read-only)
uv run gz airlock in --target <OBPI-or-WP> --dry-run # Airlock-IN preflight membrane (diagnostic-only; NO-GO reports but exits 0)
uv run gz airlock out --target <OBPI-or-WP> --dry-run # Airlock-OUT exit drift-diff membrane (diagnostic-only; surfaced drift reports but exits 0; never writes L1)
uv run gz obpi repudiate OBPI-<X.Y.Z-NN-slug> --cause <enum> --reason "..." --attestor "<human>" # Repudiate fraudulent/erroneous completion (reverse-and-keep; OBPI stays live)
uv run gz obpi withdraw OBPI-<X.Y.Z-NN-slug> --reason "..." --attestor "<human>" # Withdraw OBPI from counts (permanent retirement; witnessed transition)
uv run gz obpi supersede OBPI-<X.Y.Z-NN-slug> --by OBPI-<X.Y.Z-MM> --rationale "..." --attestor "<human>" # Supersede one OBPI by another (witnessed transition; superseded node marked in graph)
uv run gz obpi block OBPI-<X.Y.Z-NN-slug> --reason "..." --next-action "..." # Record an outstanding operator ruling (reversible, unattested; blocks pipeline launch)
uv run gz obpi unblock OBPI-<X.Y.Z-NN-slug> --ruling "..." --operator "<who>" # Record the ruling verbatim and release the block
uv run gz obpi lock claim OBPI-<X.Y.Z-NN-slug>  # Claim OBPI work lock
uv run gz obpi lock release OBPI-<X.Y.Z-NN-slug> # Release OBPI work lock
uv run gz obpi lock check OBPI-<X.Y.Z-NN-slug>  # Check if OBPI is locked
uv run gz obpi lock list               # List active OBPI work locks
uv run gz obpi complete OBPI-<X.Y.Z-NN-slug> --attestation-text "<verbatim user words — session evidence>"
uv run gz obpi emit-receipt OBPI-<X.Y.Z-NN-slug> --event completed --attestor "<name>" --evidence-json '{...}'
uv run gz mx enter --rts <RTS-id> --reason "<text>" --attestor "<operator>"  # Open the MX hangar under its return to service package (operator only)
uv run gz mx exit --attestor "<operator>" --operator-text "<words>" # Return to service (hard gate; operator signs, RP-12 224)
uv run gz mx renew --attestor "<operator>"                   # Renew the open session's lease (no guard runs)
uv run gz mx repair --attestor "<operator>"                  # Repair an unreadable, missing or unbound marker
uv run gz mx rts new --slug <slug> --why "<text>" --contract <path>  # Write a return to service package (W32)
uv run gz mx rts carry <RTS-id> <package-id> ...             # Add packages to its carried set, add-only
uv run gz mx rts bind <RTS-id> --attestor "<operator>" --operator-text "<words>" # Bind an older open session once
# While the hangar is open, normal releases are refused (exit 3): gz patch release and
# gz closeout block until you gz mx exit (ADR-0.0.74 hardening). Dry-run preview is unaffected.
uv run gz permitted-entry --target <path> --recon  # Airlock ad-hoc door (recon; light repair at most)
uv run gz flags                       # Display feature flags
uv run gz flag explain <flag>         # Inspect one flag
uv run gz migrate-semver              # Record SemVer rename events
uv run gz register-adrs               # Register existing ADR packages
```

Skill-based entry points:

```text
/gz-adr-create
/gz-adr-manager   # compatibility alias for /gz-adr-create
/gz-obpi-brief
/gz-obpi-pipeline OBPI-<X.Y.Z-NN-slug>
/gz-obpi-sync ADR-<X.Y.Z>
/gz-adr-sync ADR-<X.Y.Z>
/gz-adr-sync
```

### Validation and proof surfaces

```bash
uv run gz cli audit
uv run gz check-config-paths
uv run gz validate --documents --surfaces
uv run gz preflight                           # Detect stale artifacts
uv run gz obpi validate --adr ADR-<X.Y.Z> --authored
uv run gz adr evaluate ADR-<X.Y.Z>
uv run gz readiness evaluate
uv run gz parity check
uv run mkdocs build --strict
```

### Receipt-shape integrity (ADR-0.0.36)

```bash
uv run gz validate --receipt-shape  # Refuse post-cutoff deprecated receipt shapes (exit 3 on violation)
```

Fails closed when any `obpi_receipt_emitted` event dated on or after the ADR-0.0.36 cutoff
(`2026-04-26`, read from ADR frontmatter) carries: `attestation_requirement: optional`,
`obpi_completion: completed` without the `attested_` prefix, or `attestor` matching `^agent:`.
Pre-cutoff receipts: warn-only when `data/historical_self_close_waivers.json` is absent;
fail-closed on unwaivers when the waiver list is present (authored under OBPI-0.0.36-04).

### Rendition lineage and coherence (ADR-0.0.37 / ADR-0.35.0 cluster)

```bash
uv run gz validate --rendition-freshness         # Corpus-vs-rendition fingerprint drift
uv run gz validate --rendition-floor-coherence   # Invariant-tier PRESENCE in the rendition
uv run gz validate --rendition-lineage           # Owned-section DERIVATION from the corpus
```

Three complementary content witnesses over `.gzkit/renditions/<surface>/<consumer>.md`, each
asking a different question about the same seam: freshness asks whether the committed
rendition's frozen corpus fingerprint still matches the corpus as a whole; floor coherence
asks whether every `tier: invariant` corpus entry's text is present *somewhere* in the
rendition (a substring test); lineage asks whether each section the surface's ownership
declaration marks `corpus-owned` *equals* what the corpus currently materializes for that
section (a per-section derivation test). Prose hand-authored straight into an owned section
can leave floor coherence green while lineage fires, because the invariant text it was
looking for is present elsewhere in the file even though the owned section itself no longer
derives from canon. All three run in the default `gz check` build and resolve severity
through the shared MX checkpoint (advisory inside an open `.gzkit/mx.json` hangar,
fail-closed outside it). `--rendition-lineage` additionally discloses — never fails — any
`corpus-owned` section with no committed `<consumer>.lineage.json` sidecar as UNGRADED
(operator ruling 2026-09-11), since OBPI-0.35.0-07 has not yet published the sidecar-writing
path. Full per-flag contracts in [`gz validate`](../user/manpages/validate.md).

### Complexity doctrine surfaces (ADR-0.0.27 cluster)

```bash
uv run gz validate --complexity-doctrine-links  # Citation link integrity
uv run gz governance render --target agents-md --check   # Drift-check AGENTS.md against invariant registry
uv run gz governance render --target agents-md           # Write AGENTS.md from invariant registry
uv run gz complexity distill                     # Run a distillation pass
uv run gz complexity distill --no-prior          # Cold-start invocation
uv run gz complexity distill --allow-dated-sibling  # Same-date sibling
uv run gz complexity guide <path>                # Authoring-time hint preview (advise-band only)
uv run gz complexity guide <path> --json         # Machine-readable AuthoringHint JSON
uv run gz complexity advise <path>               # Trigger-time advisor diagnosis
uv run gz complexity advise <path> --json        # Machine-readable JSON
```

`gz complexity distill` is the destination CLI verb for the
[`gz-complexity-distill`](https://github.com/tvproductions/gzkit/blob/main/.gzkit/skills/gz-complexity-distill/SKILL.md)
skill (parent ADR-0.0.27, OBPI-0.0.27-06). It composes the OBPI-03
measurement pipeline with the OBPI-04 distillation render and emits a
dated `distilled-characteristics-{YYYY-MM-DD}.md` under
`docs/governance/complexity/`. Operator follow-up at Gate 5 fills the
per-metric Practitioner-eye observation placeholders the verb leaves
intact (REQ-0.0.27-04-10 — the OEE seam). Full options + exit codes in
[`gz complexity distill`](../user/manpages/complexity-distill.md).

`gz complexity guide` (ADR-0.0.30, OBPI-0.0.30-01) is the authoring-time preview surface. Wraps the OBPI-0.0.30-03 hint engine; emits `AuthoringHint` blocks for `advise`-band crossings only. Never blocks (exit 3 unused). Full reference in [`gz complexity guide`](../user/manpages/complexity-guide.md).

`gz complexity advise` (ADR-0.0.29, OBPI-0.0.29-03) is the trigger-time
response surface that consumes the threshold table at
`.gzkit/rules/complexity-thresholds.json` and emits an `AdvisorDiagnosis`
for every per-function `radon_cc` band crossing. Each diagnosis names the
canonical refactor archetype, the cited doctrinal authority
(Fowler / Martin / Page-Jones / Constantine), a non-empty proof tuple
linking to AST nodes, and the recommended-move excerpt sourced from the
active distilled-characteristics document. Operator moment: preview
advisor diagnosis on a file before commit. Exit codes follow the
four-code map: `0` clean or warn-band, `3` block-band crossing. Full
options + exit codes in
[`gz complexity advise`](../user/manpages/complexity-advise.md).

### Cross-repo defect routing

When a defect or enhancement against a gzkit-owned surface (the `gz` CLI,
schemas under `src/gzkit/schemas/`, validator scopes, ledger event semantics,
files under `.gzkit/**` or `src/gzkit/**`, rules under `.gzkit/rules/**`)
is surfaced from inside a consuming repository, the canonical wrapper is:

```bash
uv run gz issue file --title T --body "<gzkit-surface description>" --defect [--dry-run]
uv run gz issue file --title T --body "<gzkit-surface description>" --enhancement [--dry-run]
```

The wrapper auto-stamps a provenance trailer and routes against
`tvproductions/gzkit` regardless of the consuming repo's `git remote`. Bodies
without a gzkit-surface marker (`gz <verb>`, `.gzkit/`, `src/gzkit/`,
`gzkit.<module>`) are hard-rejected with exit 1. Doctrine: `.gzkit/rules/gh-cli.md`
§ Cross-repo filing. Operator runbook entry:
[`docs/user/runbook.md` § Cross-Repo Defect Filing](../user/runbook.md#cross-repo-defect-filing-gzkit-owned-surfaces).

---

## Concepts

### Gate system

| Gate | Name | Verification |
|---|---|---|
| 1 | ADR recorded | `uv run gz validate --documents` |
| 2 | TDD | `uv run gz test` (fast build-verification pass: `uv run gz smoke`) |
| 3 | Docs | `uv run gz lint` + `uv run mkdocs build --strict` |
| 4 | BDD | `features/` scenarios if present |
| 5 | Human attestation | `uv run gz attest ADR-<X.Y.Z> --status completed` |

Lane rule: `lite` requires Gates 1-2; `heavy` adds Gates 3-4; Gate 5 applies in every lane (ADR-0.0.36).

### Layered trust

See [State Doctrine](state-doctrine.md) for the full three-layer model, five authority rules, and conflict decision table.

| Layer | Trust source | Typical tooling |
|---|---|---|
| 1 | Runtime evidence generation | `gz implement`, `gz check`, `gz adr audit-check` |
| 2 | Ledger-driven reconciliation | `/gz-obpi-sync`, `gz audit` |
| 3 | File sync and indexing | `/gz-adr-sync`, `gz agent sync control-surfaces` |

**T0 — Distribution layer:** When promoting a new canonical surface, read [`docs/governance/distribution_invariant_catalog.md`](distribution_invariant_catalog.md) first and check it against the "Is this a T0 breach?" decision tree before authoring the surface's packaging OBPI.

### Persona framing

Every agent context frame includes a mandatory `## Persona` section (ADR-0.0.11).
Persona files live in `.gzkit/personas/` as structured markdown with YAML frontmatter
defining composable traits, anti-traits, and a behavioral grounding statement.

**Key constraints:**

- Persona frames describe behavioral identity — values, craftsmanship standards,
  and relationship to the work
- Never use generic expertise claims ("You are an expert X developer") — the PRISM
  study shows these degrade accuracy while adding no knowledge
- Traits compose orthogonally per the PERSONA/ICLR 2026 framework

**Commands:**

```bash
uv run gz personas list               # Enumerate defined personas
uv run gz personas list --json         # Machine-readable output
```

**Where persona appears:**

| Surface | Location |
|---------|----------|
| Agent contract | `AGENTS.md` § Persona |
| ADR context frames | `## Persona` section in each ADR |
| Persona files | `.gzkit/personas/*.md` |

### Storage tier escalation

Moving data from Tier A/B to Tier C is a **tier escalation** — a Heavy-lane decision
requiring its own ADR. See [Storage Tiers Reference](storage-tiers.md) for full
definitions and the exhaustive storage catalog.

**Rule:** No Tier C storage dependency (database, external server, protocol) may be
introduced without an explicit Heavy-lane ADR authorizing the escalation.

**Anti-pattern to watch for:** A Tier B cache (derived/rebuildable) that gradually
accumulates state not derivable from Tier A sources — silently becoming Tier C without
governance authorization. Periodic rebuild tests (delete Tier B, rebuild, verify no
data loss) guard against this drift.

### Feature flag system

Feature flags are **transition controls** — mechanisms for routing between old and new
behavior during migration, with the explicit expectation that the old path and the toggle
will be removed. They are not A/B experiments or analytics features.
See [Feature Flags Reference](feature-flags.md) for the full specification.

**Categories:**

| Category | Purpose | Deadline type |
|----------|---------|---------------|
| `release` | Transient feature gates | `remove_by` |
| `ops` | Operational kill switches | `review_by` |
| `migration` | Internal representation transitions | `remove_by` |
| `development` | Incomplete work gating (default `false`) | `remove_by` |

**Lifecycle:** Every flag has a deadline. A CI time-bomb test fails if any flag is past
its deadline, enforcing cleanup discipline.

**Commands:**

```bash
uv run gz flags                       # List all flags with resolved values and sources
uv run gz flags --stale               # Show only overdue flags (past review/remove dates)
uv run gz flag explain <key>          # Full metadata for one flag (category, owner, deadlines)
```

### Persona control surface

Personas define behavioral identity for pipeline agents. Files live in
`.gzkit/personas/` as markdown with YAML frontmatter.

**Schema:** `name`, `traits` (list), `anti-traits` (list), `grounding` (text).

**Read-only contract:** `gz personas list` enumerates personas without mutation.
No commands exist to create, edit, or switch personas at runtime.

**Pipeline integration:** The pipeline dispatch layer reads
`.gzkit/personas/{role}.md` at dispatch boundaries and passes the persona
body as `extra_context` to the subagent prompt.

**Exemplar:** `.gzkit/personas/implementer.md` ships with the repository.

### Cross-project persona workflow

Validating persona portability in an external GovZero-governed repository
(ADR-0.0.13 item 6):

1. Initialize the target project (creates `.gzkit/personas/` with defaults):

    ```bash
    cd ../airlineops
    uv run gz init
    ```

2. Verify persona files were scaffolded:

    ```bash
    ls .gzkit/personas/
    # Expected: default-agent.md  default-reviewer.md
    ```

3. Validate personas against the portable schema:

    ```bash
    uv run gz validate --surfaces
    ```

4. Sync personas to vendor mirrors:

    ```bash
    uv run gz agent sync control-surfaces
    ls .claude/personas/
    ```

5. Confirm no gzkit-specific content leaked:

    ```bash
    grep -ri "gzkit\|obpi\|pipeline" .gzkit/personas/
    # Expected: no output (exit 1)
    ```

**Key constraint:** The target project's persona content must be
project-specific. Default personas are starters that projects customize to
reflect their workflow. If the portable surface requires gzkit source
modifications to work in an external project, the surface is broken
(REQ-0.0.13-06-07).

### OBPI discipline

- OBPI is the atomic implementation unit.
- ADR status is a roll-up of OBPI completion plus attestation.
- **Lane inheritance:** `kind` and `lane` are orthogonal axes (ADR-0.0.17 § Decision #2). Human attestation (Gate 5) is required for every OBPI completion, whatever the lane or kind (ADR-0.0.36). Foundation-kind ADRs additionally follow the attestation walkthrough doctrine in ADR-0.0.18 regardless of lane.

### ADR series selection

When creating or promoting an ADR, pick the next available version in the correct series:

- **0.0.x (Foundation):** Infrastructure, governance framework, developer tooling. No GitHub releases.
- **0.x.0+ (Feature):** User-facing capability, external contracts, observable behavior changes. Release tags created on validation.

---

## Workflow: Create or Promote ADR

**When:** New governance work must be planned.

Skill shortcuts for ADR creation and planning:

- [`/gz-design`](../user/skills/gz-design.md) — collaborative design dialogue that produces ADR artifacts (use before formal creation)
- [`/gz-adr-create`](../user/skills/gz-adr-create.md) — create and book a GovZero ADR with OBPI briefs
- [`/gz-adr-promote`](../user/skills/gz-adr-promote.md) — promote a pool ADR into canonical package structure
- [`/gz-adr-evaluate`](../user/skills/gz-adr-evaluate.md) — score ADR quality and run red-team challenges before proceeding

### Before proposing a foundation-kind ADR

Foundation kind requires a structural witness — a registry entry in
`.gzkit/invariants/` with a non-empty `structural_witness` array. A prose-only claim
(in AGENTS.md, a pool-ADR body, or ADR prose) does not qualify.

**Three-step algorithm (from ADR-0.0.37 and ADR-0.0.18 Amendment 2026-06-06):**

1. **Identify the constitutional invariant** the proposed ADR registers. What is the
   invariant intent — the property of the system this ADR is here to guarantee? State it
   in one sentence.

2. **If no registered invariant exists yet, propose the invariant first.** Author a
   `.gzkit/invariants/<slug>.yaml` draft (schema:
   `src/gzkit/schemas/constitutional_invariant.json`) with `structural_witness` named.
   Do not author the ADR until the invariant is registered and its structural witness
   is named.

3. **Only then promote to ADR.** With the invariant registered and the structural
   witness named, the ADR can be authored — its Decision section will reference the
   registry entry. **Author it as `--kind feature`:** ADR-0.34.0 (Foundation Sunset)
   closed the `foundation` kind to new authoring, so a foundation-kind proposal is
   refused at the command handler. The grandfathered foundation ADRs already on disk
   continue to validate.

**Reference:** `docs/design/adr/foundation/ADR-0.0.37-constitutional-invariant-composition/ADR-0.0.37-constitutional-invariant-composition.md`

1. Inspect active and pending ADR state.

```bash
uv run gz status --table
```

2. If promoting from pool, use deterministic promotion.

```bash
uv run gz adr promote ADR-pool.<slug> --kind feature --semver X.Y.Z --status proposed
```

3. If reversing a promotion (e.g., the get-out-of-jail prequel sweep, or any
   ADR that was promoted but is not actually committed work), use the
   deterministic inverse:

```bash
uv run gz adr demote ADR-<X.Y.Z>-<slug> --ghi <NUMBER>
```

Demotion strips `kind`/`semver` frontmatter, moves the file from
`pre-release/` or `foundation/` to `pool/`, deletes the source package
directory (briefs + closeout form per Q1=b of the 2026-05-23 prequel), and
emits an `artifact_renamed` ledger event with `reason="pool_demotion"`. The
`--ghi` flag is mandatory for auditability. See `docs/user/manpages/adr-demote.md`.

#### Foundation ADR IDs (closed kind)

Foundation ADR IDs (0.0.x) are **nominal integers**, not sequence positions —
sparse sets (`0.0.54`, `0.0.56`, no `0.0.55`) are valid, and the IDs must never
be sorted or compared as semver (ADR-0.0.57).

**The kind is closed to new authoring** by ADR-0.34.0 (Foundation Sunset): both
`gz plan create --kind foundation` and `gz adr promote --kind foundation` are
rejected at the command handler, so no new 0.0.x ID is allocated and the
gap-filling allocator has been retired. The kind is sealed, not deleted —
`foundation` remains a valid schema enum value so the grandfathered on-disk
foundation ADRs keep validating. Route new work with `--kind feature` or
`--kind pool`.

Use `/gz-foundation-triage` to rank the existing in-flight foundations by
priority.

3. Create or update OBPI briefs for checklist items.

```text
/gz-obpi-brief
```

4. Validate briefs are authored (not template stubs).

```bash
uv run gz obpi validate --adr ADR-<X.Y.Z> --authored
```

5. Evaluate ADR and OBPI quality before proceeding.

```bash
uv run gz adr evaluate ADR-<X.Y.Z>
```

A NO GO verdict blocks pipeline execution. Address action items and re-evaluate.

5b. Pre-execution reasoning when quality signals are weak.

When `/gz-adr-evaluate` returns a low score, or when an OBPI's
implementation pass has ambiguous scope, scaffold an 8-section
reasoning walkthrough before continuing into Step 6. The CLI is
deterministic — every byte of the scaffold is rendered, never
generated by an LLM.

Two upstream skills route operators here:

- **`gz-adr-evaluate`** flags low-score dimensions (Problem Clarity,
  Decision Justification, Architectural Alignment, etc.) in its
  output and recommends `gz justify` so the missing reasoning is
  authored before the ADR is taken to defense.
- **`gz-obpi-pipeline`** at the Stage 1→2 Justification Gate routes the
  agent to `gz justify` when the approved plan has an ambiguous scope
  boundary, an unresolved integration point, or relies on a surface the
  agent has not read. The gate was authored to mechanize Prime Directive
  invariant 11 ("less than 90% sure… ask the human"); the operator retired
  that self-reported trigger on 2026-08-17 (`AGENTS.md` § Operator
  Doctrine: "Stop and ask the operator in case of uncertainty"), and the
  walkthrough remains the structured form of that ask.

```bash
# Anchor on a GHI, an OBPI, or a free-text draft
uv run gz justify <anchor> --save

# Validate the filled walkthrough before citing in attestation
uv run gz justify validate artifacts/justify/<saved-file>.md
```

The validate subverb exits 0 only when every `_[To be filled]_`
block is closed; exit 1 lists which sections remain unfilled.
Citing a validated walkthrough in OBPI Key Proof or ADR Evidence
preserves the operator's pre-implementation reasoning rather than
post-hoc reconstruction (per `docs/governance/arb-middleware.md`
§ Why receipts, not narrative).

See [`/gz-justify`](../user/skills/gz-justify.md) and
[`commands/justify.md`](../user/manpages/justify.md) for the full
walkthrough protocol.

### Step 5c: Focused-context payload (`gz context`)

When loading a single ADR's worth of context into an agent harness
(target ADR body, every OBPI brief under that ADR, the covering-test
file paths grouped by REQ, and a governance-rules section naming lane
/ lifecycle / current gate / next action), invoke `gz context` rather
than asking the agent to discover the bundle by repeated reads.

```bash
# Render the focused-context payload to stdout
uv run gz context ADR-<X.Y.Z>
```

The payload is plain Markdown without ANSI escapes, suitable for
verbatim piping. Exit 1 with a `BLOCKERS:`-prefixed stderr line names
an unresolvable ADR ID. See [`manpages/context.md`](../user/manpages/context.md)
for the option reference and exit-code matrix.

6. Validate artifact and document integrity.

```bash
uv run gz validate --documents
uv run gz check-config-paths
```

---

## Workflow: OBPI Increment

**When:** Implementing one checklist item.

`gz obpi acceptance` preserves the canonical requirement population, executed
proof, and independently verified finding closure across pipeline stages.
Stage 4a prepares the review input; Step 4b approves current proof before
attestation is requested. Historical narrative alone cannot reopen acceptance.
See [acceptance obligations](acceptance-obligations.md) and the
[command reference](../user/manpages/obpi-acceptance.md).

Step 4b replays the proof it judges. `gz obpi adversary-workspace` builds the
disposable writable checkout the independent reviewer executes in; its
`source_digest` binds each replay record to the exact reviewed bytes, and a claim
the record does not support is refused at import (GHI #961). See the
[adversary workspace reference](../user/manpages/obpi-adversary-workspace.md).

Skill shortcuts for OBPI execution:

- [`/gz-obpi-pipeline`](../user/skills/gz-obpi-pipeline.md) — post-plan execution pipeline (implement, verify, present, sync)
- [`/gz-obpi-specify`](../user/skills/gz-obpi-specify.md) — generate a new OBPI brief with correct headers and evidence stubs
- [`/gz-obpi-lock`](../user/skills/gz-obpi-lock.md) — claim or release OBPI work locks for multi-agent coordination
- [`/gz-plan-audit`](../user/skills/gz-plan-audit.md) — pre-flight audit to verify plan aligns with OBPI brief scope

1. Orient on current state and the parent ADR.

```bash
uv run gz adr status ADR-<X.Y.Z> --json
uv run gz status --table
```

2. Validate the target brief is authored (not a template stub).

```bash
uv run gz obpi validate <path-to-brief> --authored
```

3. Plan the OBPI and exit plan mode with an approved plan.
4. Invoke the OBPI execution pipeline. Each stage's procedure is served by the
   runtime at stage entry as a `Stage N procedure: <path> (sha256 <digest>)`
   pointer; the skill body carries the invocation text only (OBPI-0.35.0-20).

```text
/gz-obpi-pipeline OBPI-<X.Y.Z-NN-slug>
```

Use compatibility entry points when implementation or verification already
exists:

```text
/gz-obpi-pipeline OBPI-<X.Y.Z-NN-slug> --from=verify
/gz-obpi-pipeline OBPI-<X.Y.Z-NN-slug> --from=ceremony
```

4. Inside the pipeline, implement + verify Gate 2 (+ Gate 3 when docs change).

```bash
uv run gz implement --adr ADR-<X.Y.Z>
uv run gz closeout ADR-<X.Y.Z> --dry-run
uv run gz lint
```

5. Present the OBPI acceptance ceremony before marking the brief `Completed`.
6. Sync audit and ADR table state after the ceremony.

Pipeline rules:

- verify -> reviewer dispatch -> ceremony -> sync is mandatory
- every OBPI completion is fail-closed on human attestation, in every lane and kind (Gate 5, ADR-0.0.36); foundation-kind work (any lane) additionally follows ADR-0.0.18 walkthrough discipline
- if concurrent execution is needed before lock parity exists, stop with
  `BLOCKERS`

### Reviewer agent protocol (ADR-0.23.0)

After verification passes and before the ceremony, the pipeline dispatches an
independent **reviewer agent** with fresh context to verify the OBPI delivery:

1. The reviewer receives: OBPI brief, closing argument, changed files, doc files
2. The reviewer produces a structured assessment:
   - **promises-met** — yes/no per requirement, with evidence
   - **docs-quality** — substantive / boilerplate / missing
   - **closing-argument-quality** — earned / echoed / missing
   - **verdict** — PASS / CONCERNS / FAIL
3. The assessment is stored as `REVIEW-OBPI-X.Y.Z-NN.md` in the ADR's `briefs/` directory
4. The Stage 4 ceremony presents the assessment to the human attestor

The reviewer is read-only and does not fix problems — it identifies them.
A FAIL verdict does not block the pipeline; the human attestor decides.

```bash
# Verify reviewer assessment artifact exists after pipeline
ls docs/design/adr/**/briefs/REVIEW-OBPI-*.md
```

---

## Workflow: Reconciliation and Drift Detection

**When:** Before closeout, after multi-session work, or when status drift is suspected.

Skill shortcuts for reconciliation (run in trust order — Layer 2 before Layer 3):

- [`/gz-obpi-sync`](../user/skills/gz-obpi-sync.md) — audit briefs against evidence, fix stale metadata, write ledger proof (Layer 2)
- [`/gz-adr-sync`](../user/skills/gz-adr-sync.md) — end-to-end ADR governance sync: evidence discovery, ledger reconciliation, and registration (Layers 1-3)

Run in trust order:

```text
/gz-obpi-sync ADR-<X.Y.Z>   # OBPI brief evidence (Layer 2)
/gz-adr-sync ADR-<X.Y.Z>         # ADR-scoped reconciliation (Layers 1-2)
/gz-adr-sync                     # Full registration and status refresh (Layer 3)
```

Then verify no unresolved evidence gaps:

```bash
uv run gz adr audit-check ADR-<X.Y.Z>
uv run gz adr status ADR-<X.Y.Z> --json
```

If `audit-check` fails, fix the referenced OBPI brief evidence and rerun until PASS.

---

## Workflow: ADR Closeout and Audit

**When:** All linked OBPIs are completed and evidenced.

Skill shortcuts for the closeout and audit ceremony:

- [`/gz-adr-closeout-ceremony`](../user/skills/gz-adr-closeout-ceremony.md) — execute the full closeout ceremony protocol for human attestation
- [`/gz-adr-audit`](../user/skills/gz-adr-audit.md) — Gate-5 audit templates and procedure for ADR verification

1. Pre-closeout blocking check.

```bash
uv run gz adr audit-check ADR-<X.Y.Z>
```

2. Closeout ceremony initiation (dry-run first, then live).

```bash
uv run gz closeout ADR-<X.Y.Z> --dry-run
uv run gz closeout ADR-<X.Y.Z>
```

3. Human attestation.

```bash
uv run gz attest ADR-<X.Y.Z> --status completed
```

4. Post-attestation audit and accounting.

```bash
uv run gz audit ADR-<X.Y.Z>
uv run gz adr emit-receipt ADR-<X.Y.Z> --event validated --attestor "<attestor-handle>" --evidence-json '{"scope":"ADR-<X.Y.Z>","date":"YYYY-MM-DD"}'
```

Rules:

- Do not run `gz audit` before attestation.
- Do not treat passing checks as implied attestation.
- Record attestation terms explicitly (`Completed`, `Completed — Partial: <reason>`, `Dropped — <reason>`).
- Both the closeout ceremony (EXECUTE→ATTESTATION edge) and `gz audit` invoke the **same bound fidelity gate** (`gz adr fidelity`), which RUNS the ADR Decision's `## Fidelity Assertions` against the running system — the bound replacement for the prose 'Demonstrate Value' step (ADR-0.0.73). A failed assertion blocks the ceremony; a missing block is flagged with a warning (presence is hard-enforced at ADR closeout, Boundary Invariant #4). Do not substitute agent prose for the gate.
- **Test-shape inventory (GHI #571):** `uv run gz test-shape` reports advisory test-shape debt — tautological content-echo operations with their proposed disposition, and output/render assertions with whether the `# output-contract:` carve-out is declared. It always exits 0. The fail-closed *growth* gate is `uv run gz validate --tautological-test-audit`; the inventory routes the cleanup the gate cannot describe. Only **BEHAVIOR** REQs carry `@covers` tests — never author one to make a SUPPORT or STRUCTURAL-FENCE REQ appear covered (ADR-0.0.59).
- **RED falsifiability gate (GHI #642):** `@covers` parity proves a BEHAVIOR REQ has a covering test; it never proves that test can fail. `uv run gz arb red --req REQ-<X.Y.Z-NN-MM> --obpi OBPI-<X.Y.Z-NN-slug>` runs the covering test against the base tree with the production hunks withheld and records a `red_receipt_emitted` event carrying a `failure_class` of `assertion` (strong RED), `error` (weak RED — failed for the wrong reason), or `none` (the test passed without its implementation and therefore cannot fail). `uv run gz validate --red-parity`, a bound `gz check` step, fails closed on a missing witness or a `none` verdict.
- **A control's red-green pair (RP-12 rulings 267, 270, 272 and 274):** a control restored in the drydock is accepted only on the QAI's review of one red-green pair. For a code control `uv run gz arb pair --commit <sha> --point <red point>` runs the red half on `gz arb red --commit`'s hunk reversion and the green half as the commit's own tests on its own tree, writes each run's receipt and a `gzkit.arb.pair_receipt.v1` naming both, and exits 1 unless paired; `uv run gz wp inspect <WP-id> --order <ORD-id> --point <red point> --model <tier> --pair-receipt <path>` mints the red witness's QAI dispatch on it. A skill's or rule's pair is its declared self-test's receipt, which RP-13 builds. Each row of RP-12's § Mode Contract names the red point that accepts it, and `uv run gz validate --mode-contract-accepted`, in every `gz check`, refuses an Accepted cell that point's signature on the ledger does not derive (ruling 275): a cell turns `accepted` only after the QAI's review signs the point.
- **An order's final inspection (RP-12 rulings 271 and 273):** once a frozen repair order owes no unsigned point and is accepted, `uv run gz wp inspect <WP-id> --order <ORD-id> --point <ORD-id>/final --model <tier>` mints the QAI's final inspection, whose brief checks the record complete, every tag cleared with its surface restored and every point signed. `uv run gz wp order close` refuses a proceed, a redirect or a terminate of a frozen order until an accepted inspection with no finding signs `<ORD-id>/final`; a pause, and an order never frozen, close without it.
- **Guard canary review (GHI #1154, GHI #1161):** a canary in `data/guard_canaries.json` binds one reviewed mutant to one registered enforcement claim. The unit tier checks every binding on each run, and the `Guard canary sweep` step of `uv run gz check --full` applies every mutant to an isolated copy and fails when its designated test does not kill it (GHI #1191). While the drydock holds the slow alarms off, the sweep runs no mutant, a missing canary waits for the exit (a stale binding still fails) and session start lists no pending review (operator ruling 2026-12-17). The operator's review is recorded with `uv run gz canary review --claim <claim-id> --attestor <id> --operator-text "<verbatim>"`, which appends a `guard_canary_reviewed` event at the canary's current binding. That event is the review's only witness: `reviewed_by` is a projection, a rebound canary needs a fresh review, and session orientation lists the canaries still pending.
- **Withdrawing a legacy unit (RO-14 act 7):** `uv run gz wp withdraw-legacy <OBPI-id> --reason "<why>" --attestor g0` is the successor to `gz obpi withdraw`. It is one-way, takes a human witness, and reads as a withdrawal everywhere the old event does.
- **The run of a work package (drydock RO-14, `docs/governance/harbor-ro14-obpi-forward-migration.md`):** `uv run gz wp dispatch` books each dispatch and refuses the fix cycle past the bound (GHI #1200); `uv run gz wp block` escalates with the runtime's own count; `uv run gz wp unblock` books the resolver's answer, the operator's on `--attestor` and their words in `--operator-text`, and at the bound it names one exit, and `--lift` books the operator's lift of any stop without a resolution (RP-12 rulings 222, 223 and 225); `uv run gz wp runs` reports every run in flight, replayed from those rows with no marker read (GHI #1203); a blocked, accepted or stopped package fences production writes across the tree, read from the ledger (GHI #1206); with `--order` the three verbs run an order of a repair package (`docs/governance/harbor-ro12-contractor-kit.md`, RP-12 rulings 57 to 59): a dispatch only against a REQ the commenced order's freeze holds, the craftsman's two roles excepted, each naming no REQ and subject to the order itself, a `Repair` dispatch on the frozen order and a `Restoration` dispatch on the commenced one (rulings 108, 109 and 130 to 132), each hung or cleared tag owing an (I) point, inspected only by the QAI dispatch `uv run gz wp inspect` mints against an owed point with the brief it composes, `gz wp dispatch --role QAI` refused, a frozen order's acceptance admitting the inspection alone, commencement held until each hanging point is signed and readiness until every point is (rulings 14, 236 and 242 to 248), a frozen order's dispatch open to ruling 40's guard (ruling 134) and neither craftsman role held by a stopping exit (ruling 135), a block holding that order alone, a frozen order not yet commenced fencing its sealed footprint's `src/` paths alone, in the write hook before its MX demotion and in the commit guard, an empty seal holding the tree and, above the demotion, an unreadable ledger every production write (rulings 116, 145 to 148), and a blocked, accepted or stopped order fencing the tree as a package does; `uv run gz wp acceptance <ORD-id>` runs acceptance on the order's own frozen REQs, and `uv run gz wp order accept` refuses until it reads ready and the sealed footprint holds, a refusal naming every blocker, the footprint among them (ruling 88), and a stopped order excused but whether it read ready booked, the fact its Gate 5 reads (rulings 60 and 84), and it refuses every order, a stopped one included, while a tag the order hung is not cleared, naming each tag and the clear's steps (refusal 6, rulings 129 and 142); `uv run gz wp order close` is Gate 5 at the order, from accepted or, as a terminate, from opened, with the decision, the attestor, the operator's verbatim words and the one field the decision names, a redirect naming an opened order of the same package and a subagent's call refused (rulings 73 to 77), and a proceed refused unless the acceptance booked the order ready (rulings 80 and 84) and when another order's proceed already holds one of its REQs at that revision (ruling 82); an order's freeze names at least one REQ (ruling 61); a repair package's run is its orders', so its dispatch, block and unblock name `--order` and a carried issue is never a subject or an obligation (rulings 44 and 64); `uv run gz wp order commence` and `uv run gz wp order accept` cross the airlock on the package's slice (ruling 65), and the order and requirement stores never count against the footprint (ruling 66); `uv run gz wp acceptance` runs proof and reviews on a work package, `uv run gz wp accept` refuses until it reads ready, and three adversarial rounds with a mapped finding stop for the operator (GHI #1028).
- **Work packages (drydock RO-5, `docs/governance/harbor-ro5-work-packages.md`):** the record is `data/catalog/work_packages.json`, written only by `uv run gz wp new` and `uv run gz wp attach`, and checked by `uv run gz validate --catalog`. The lifecycle is `work_package_transitioned` through `uv run gz wp initiate`, `uv run gz wp freeze`, `uv run gz wp commence`, `uv run gz wp accept` and `uv run gz wp close` (Gate 5, attestor never defaulted) for a work package; a repair package moves only from `uv run gz wp initiate` to `uv run gz wp close`, its orders carrying the run, and its close keeps the payload every close carries less a decision of its own, waiting until at least one order is closed and every order is closed through `uv run gz wp order close`, and until every tag its orders hung is cleared (refusal 6, rulings 30 and 142), and recording each order's decision, the operator's words in `--operator-text` recorded on it, a subagent's call refused (RP-12 rulings 44, 62, 76, 77, 79 and 225); every change is `work_package_changed` through `uv run gz wp change`, naming its rung, which decides who approves: pen and ink the coordinator's, marked with the open MX session's id, and every other rung the operator's, on `--attestor` and their words in `--operator-text`, a subagent's call refused (rulings 221 and 226). Attaching an issue labels it `repair` and comments the package id on GitHub before the store is written (a `gh` failure writes nothing); `ghi-close` books `work_package_issue_closed` through `uv run gz wp resolve`, which never closes the package. Objective quality evidence is appended to a live package with `uv run gz wp evidence` (amendment 1), never edited or removed. `uv run gz wp show <id>` reads a package with its history. An order (RP-12 O2, `docs/governance/harbor-ro12-contractor-kit.md` rulings 43 to 47) is `data/catalog/orders.json`, `ORD-<NN>-<slug>`, written only by `uv run gz wp order new` and read by `uv run gz wp order show`; its kind is its package's, and `uv run gz validate --catalog` refuses an order outside a repair package until RP-14. Its lifecycle is `order_transitioned`: `uv run gz wp order new` books `opened` on the operator's words before it writes the record (ruling 52), and `uv run gz validate --catalog` refuses a store missing an order the ledger names. `uv run gz wp order freeze` books `frozen` on a baseline of the package's own repair REQs, each in one live order's baseline at a time, an accepted order holding its REQs until its Gate 5 (rulings 53 and 82), never one a proceed holds at that revision (ruling 81) and never a superseded REQ, the refusal naming each head of its chains (rulings 85 and 87), seals the repair package's footprint (ruling 56) and approves the package's alterations no earlier order's freeze approved (ruling 63); `uv run gz wp order commence` books `commenced`, the coordinator's unstamped call, once every tag issued on the order is hung, or with none issued on a stated `--no-isolation` recorded on the event, refused with a tag issued, a stopped order excused (rulings 108, 117, 143 and 144); `uv run gz wp order show` reads the state, the baseline and the REQs a proceed holds from the ledger (ruling 78). A repair requirement (rulings 45, 48) is written to `data/catalog/reqs.json`, marked `repair` and held on its package, only by `uv run gz wp req new`, which refuses a work package, a package not open, and a problem report the package does not carry; catalog REQs stay RP-11's intake. The tag-out log (RP-12 O3, rulings 110 to 125) is ledger events: `uv run gz wp tag issue` books `tag_issued`, the whole line item, on an opened or frozen order of an initiated repair package, with the next `TAG-<NN>-<slug>`, under check level C or D, held by the open MX session as the coordinator's mark, a subagent's call refused; its surface `<kind>:<name>` resolves against `gz validate`'s scopes, `gz check`'s steps, the hooks `.claude/settings.json` registers and `.pre-commit-config.yaml` declares, and the tree, and a surface carries one open tag at a time; `uv run gz wp tag show` renders the log read-only, the open tags by default and every tag, each read open or closed, with `--all`, a tag reading closed once its order has closed; `uv run gz wp tag hang` books `tag_hung`, the issue's line item copied, on a frozen order not blocked, from the call stamped with the live Repair dispatch on the tag's order that `--dispatch` names, the open MX session recorded as its holder, an unstamped call refused, and a hung tag reads open until its clear (rulings 129 to 133); `uv run gz wp tag authorize` books `tag_clearance_authorized`, the coordinator's unstamped call recorded with the open MX session, on a hung tag of a commenced order not blocked, the repair activity marked not available from the hanging dispatch's end or void and a live hanging dispatch refused (rulings 7, 114, 115, 118 and 138); `uv run gz wp tag clear` books `tag_cleared`, the position found among `off`, `advisory`, `recording` and `on`, on an authorized tag of a commenced order not blocked, from the call stamped with the live Restoration dispatch on the tag's order that `--dispatch` names, refused when a subagent that claimed the hanging dispatch claimed it too, and a cleared tag reads closed; a position found other than the hung one books a block on the order written by the runtime, exits 3 and leaves the tag hung (rulings 129 and 137 to 140). The maintenance record (RP-12 O4, rulings 8 and 166 to 177) is ledger events: `uv run gz wp entry book` books `entry_booked`, the next `ENT-<NN>-<slug>`, a voided number never reissued, what was done and the measurement before and after with its witness, none blank, from the call stamped with the live Implementer, SingleDriver or Restoration dispatch `--dispatch` names, on that dispatch's commenced order not blocked, an order stopped by an exit included, read from the dispatch record, with the open MX session; the commit landing the work names the entry in its subject; `uv run gz wp entry show` renders the record read-only, oldest first, each entry with its order's Gate 5 as its signature once the order closes. `uv run gz wp discrepancy record` books `discrepancy_recorded`, the next `DSC-<NN>-<slug>`, always on an order of an initiated repair package in any state but closed, graded `blocks-return-to-service` or `due-by-event` with the event in text, from the coordinator's unstamped call naming `--order` for any source but an inspector's rejection or a live performer's stamped call recording a find in the work on its own order; `uv run gz wp discrepancy clear` books `discrepancy_cleared` from the coordinator's unstamped call alone, on an entry or a cleared tag of the line's package or an open issue `gh` confirms, an unreadable issue exiting 2, with root cause and corrective action on a blocking line or one whose `--recurs` meets the recurrence threshold (RP-12 rulings 9, 172, 178 to 181). `uv run gz wp discrepancy show` renders the list read-only, the open lines by default and every line with `--all`, each with its clear. The `gz-wp` skill wields the verbs.
- **The requirements catalog (RP-11, `docs/governance/harbor-ro11-intake.md`):** a capability is written to `data/catalog/capabilities.json` only by `uv run gz catalog capability`, on the operator's word, taking its family, a name and a scope; its code is the family's code and next number, a retired code never reused, and the store is checked against `uv run gz validate --catalog`'s capability rules before it is written (rulings 6 and 7; the contract's § Rulings of 2026-12-17). No ledger event is booked for a capability. An outcome is admitted only by `uv run gz catalog admit`, on the operator's word, with its REQs or none: inside the ledger's one lock it books the intake (no state to `queued`, carrying the outcome record and the REQ ids) and one `catalog_req_admitted` per REQ, then writes `data/catalog/outcomes.json` and `data/catalog/reqs.json` record by record; a store write that fails is finished by `uv run gz catalog admit --resume <OUT-id>`, which restores exactly what the ledger admitted or stops and reports (RP-11 Path 1, operator 2026-12-20). A REQ is added to an admitted outcome only by `uv run gz catalog req`, booked as `catalog_req_admitted` before `data/catalog/reqs.json` is written, `uv run gz catalog req --resume <REQ-id>` finishing a failed write; a REQ added to an approved outcome makes its approval stale until renewed (requirements model § 13.6 correction 2). An admitted record is changed only by `uv run gz catalog edit`, booked as `catalog_edited` with its editor and approver before the store is written; a clarified statement or criteria raises the counter and resets no proof, approval or fix-cycle count, and an edit to an approved outcome's statement or REQ set makes a renewal due. An edit whose store write failed is finished by `uv run gz catalog edit <id> --resume`; no resume books again, and each refuses a record held in another form than its last booked one, naming the fields (REQ-0023). From the moment an order's freeze, a package's own freeze or a landed close binds a REQ, no field of it is edited, nor its outcome's `statement`, `modules` or `user_facing`, and closing the order or package unlocks nothing; only the operator's reopening unlocks a catalog REQ or those fields: `uv run gz catalog reopen` returns the outcome to `designing` on their words, booking the REQs named, why, the words and the attestor, makes a new approval due, and is the act a `reopen` exit at the fix-cycle limit reports (REQ-0026); a bound repair REQ is superseded with `uv run gz wp req new --supersedes`. An outcome never released is withdrawn only on the operator's words, once no open package names it: `uv run gz catalog withdraw` books the terminal `withdrawn`, then sets `retired`, and `--resume` finishes a failed store write; it locks the outcome and all its REQs for good, and no package naming it is written or initiated (REQ-0027). The edit verb refuses a locked record and `uv run gz validate --catalog` judges every booked edit by the same lock; a voided binding never locked, a discharged one still does (REQ-0025). A repair REQ's start, `repair_req_started`, is booked by `uv run gz wp req new` or, for one written before starts were booked, by `uv run gz wp req record-start <REQ-id> --commit <sha>`; an unverified start is accepted only on the operator's words by `uv run gz wp req accept-start`. `uv run gz validate --catalog` replays them all and fails a record that is not its last booked form (REQ-0024). An admitted outcome's `designing`, `blocked` and `deferred`, and the return to a side state's origin, are booked only by `uv run gz catalog transition`, the operator's words its evidence; `queued`, `specified`, `verified`, `validated`, `released` and `withdrawn` have their own writers, and `validated` is derived (requirements model § 13.6). An outcome's specification is approved only by `uv run gz catalog approve`, on the operator's words with a human attestor: it books `outcome_specification_approved` with the committed document's commit and the REQ set at revisions, at least one, and on a first approval the move from `designing` into `specified`, before writing the outcome's `specification` field; `--resume` writes the field from the newest approval (requirements model § 13.6 correction 2). The `gz-catalog` skill wields these verbs.
- **The classic ADR (requirements model § 13.1, `docs/governance/harbor-classic-adr-change-order.md` § The settled design):** one architecture decision per record, `ADR-nnnn-<slug>`, its editions `ADR-nnnn-nnn-<slug>.md` under `docs/design/decisions/`, its state `proposed`, `Current` or `Retired` read from the ledger alone. `uv run gz adr new` writes a proposed decision's first edition from the classic template, taking the next number, and books nothing; `uv run gz adr revise` writes the next edition for an editorial change, refused once Retired, a different choice being a new ADR. An edition is made Current only by `uv run gz adr approve <decision> --edition <nnn> --attestor g0 --operator-text "<verbatim>"`, refused unless the edition is committed as it stands: inside the ledger's one lock it books `adr_edition_approved` with the edition's commit and body SHA-256, then writes the edition's frontmatter, its mirror. `uv run gz adr retire <decision> --reason "<why>" [--replaced-by <decision>]`, with the same attestor and words, books `adr_retired` and then writes the retirement fields; a Retired decision is never approved, revised or retired again. Each booking verb's `--resume` rewrites the frontmatter from the ledger, booking nothing. `uv run gz adr show` reads the state from the ledger, the editions, and the significant catalog REQs (ASRs) whose `decided_by` names the decision, a flag set by `uv run gz catalog req --significant --decided-by`.
- **Scope gate (GHI #1181):** `gz obpi complete` exits 3 when an uncommitted file lies outside the closing brief's Allowed Paths; `gz obpi precomplete` reports the same finding before attestation. gzkit's own records never count (`GZKIT_RECORD_PATHS` in `src/gzkit/hooks/obpi.py`, plus the brief and its package's `logs/`). `gz airlock out` holds the same changed files against the same Allowed Paths and reports them as findings (GHI #1185); it does not refuse.
- **REQ-coverage gate (ADR-0.0.25):** `gz obpi complete` exits 3 when any REQ in the closing brief's `## Acceptance Criteria` lacks a passing `@covers`-decorated test. Use `uv run gz covers OBPI-<X.Y.Z-NN-slug>` to check coverage before invoking completion. The same gate mirrors to `gz adr emit-receipt --event closed`: an ADR cannot close while any OBPI has an unwaived REQ gap. A **BEHAVIOR** REQ cannot be waived: `--accept-uncovered` is refused on every lane, because BEHAVIOR's only proof channel is a `@covers` test (ADR-0.0.59, GHI #537). SUPPORT and STRUCTURAL-FENCE REQs never reach the waiver path — they are exempt from the coverage gate by proof channel — so the flag has no REQ kind it may waive. The refusal fires on kind, before the `--attestor-present` gate; no transport mechanism gates it (GHI #587 stands).

---

## Workflow: Task-Level Governance

**When:** Managing TASK entities in the current execution lineage:
ADR > OBPI > local REQ > TASK. This is task allocation and brief-local proof
binding, not ownership of durable catalog requirements. Under the
[2026-09-25 hierarchy amendment](build-to-1.0-campaign-2026-09-20.md#amendments-2026-09-25),
briefs reference identifiable requirement states and retain local criteria;
current identifiers and proof bindings continue until governed migration.

```bash
uv run gz task list OBPI-<X.Y.Z-NN-slug>              # List tasks for an OBPI
uv run gz task start TASK-<id>                    # Start a pending task
uv run gz task complete TASK-<id>                 # Complete an in-progress task
uv run gz task block TASK-<id> --reason "..."     # Block with reason
uv run gz task escalate TASK-<id> --reason "..."  # Escalate with reason
```

---

## Workflow: Chores and Maintenance

**When:** Running scheduled maintenance, code quality checks, or repository hygiene.

Skill shortcuts for maintenance workflows:

- [`/gz-chore-runner`](../user/skills/gz-chore-runner.md) — run a chore end-to-end (show, plan, advise, fix, validate, run, audit)
- [`/gz-check`](../user/skills/gz-check.md) — run full quality checks in one pass (lint, typecheck, test, docs)
- [`/gz-arb`](../user/skills/gz-arb.md) — quality evidence workflow with structured JSON receipts
- [`/gz-tidy`](../user/skills/gz-tidy.md) — report maintenance findings (exit 3 on a breach); `--fix` regenerates control surfaces

```bash
uv run gz chores list                      # List declared chores
uv run gz chores show <slug>               # Display CHORE.md for one chore
uv run gz chores advise <slug>             # Dry-run criteria and report status
uv run gz chores plan <slug>               # Show plan details for one chore
uv run gz chores run <slug>                # Execute and log one chore
uv run gz chores status                    # Which chores are due or overdue, without running any
uv run gz chores audit --all               # Audit log presence for all chores
uv run gz chores propose-ghi <slug>        # File GHIs for unfiled cluster proposals in proofs/
```

Frontmatter-ledger reconciliation (ADR-0.0.16 OBPI-03):

```bash
uv run gz frontmatter reconcile --dry-run  # Preview ledger-wins rewrites
uv run gz frontmatter reconcile            # Apply rewrites; emit receipt under artifacts/receipts/frontmatter-coherence/
uv run gz frontmatter reconcile --json     # Receipt JSON to stdout
```

Maintenance gate commands:

```bash
uv run gz tidy                             # Run maintenance checks
uv run gz format                           # Auto-format code
uv run gz typecheck                        # Static type checks
uv run gz drift                            # Detect spec-test-code drift
uv run gz covers ADR-<X.Y.Z>              # Trace test-to-requirement coverage
uv run gz skill new <name>                 # Create a new skill scaffold
uv run gz skill list                       # List all discovered skills
uv run gz interview                        # Run interactive governance interviews
uv run gz knowledge generate               # Generate the OKF knowledge bundle
uv run gz knowledge refresh                # Refresh the bundle idempotently from current sources
```

The generated bundle lives at `.gzkit/governance/knowledge/`. It is an **orientation aid**
only — never cite its frontmatter or links as governance evidence (Boundary Invariant 1,
ADR-0.30.0). The progressive-disclosure navigation path is documented in
`docs/user/concepts/okf-navigation.md`.

The doctrine governing which content belongs under `.gzkit/` (gzkit-core canon) vs
`docs/` (adopter-authored project content) is at
`.gzkit/governance/knowledge/content-boundary.md`.

---

## Workflow: Session Handoffs

**When (MUST):**

- Session ending with incomplete OBPI work
- Scope switch between ADRs
- Explicit human request

See [`/gz-session-handoff`](../user/skills/gz-session-handoff.md) for full details on creating and resuming session handoffs with staleness classification.

**Procedure:**

```text
/gz-session-handoff CREATE
/gz-session-handoff RESUME
```

The skill wields the `gz handoff` verb, which routes handoff authoring through
the fail-closed validation gate (ADR-0.0.65):

```bash
uv run gz handoff list --adr ADR-<X.Y.Z>       # list handoffs newest-first
uv run gz handoff resume --adr ADR-<X.Y.Z>     # computed position, picture, staleness, next steps
uv run gz handoff create --adr ADR-<X.Y.Z> --slug <slug> --agent <id> --decisions "<text>" \
  --summary "<text>" --context "<text>" --next-steps "<text>" --pending "<text>" \
  --verification "<text>" --evidence "<text>" \
  --tactical "<text>" --operational "<text>" --strategic "<text>" \
  [--turnover-note "<text>"]  # CREATE needs all seven sections and the picture; in the hangar the Shift Turnover is composed
uv run gz handoff rulings [--limit N] [--search TEXT]  # the append-only settled-ruling corpus (GHI #838)
uv run gz handoff decide --handoff <path> --session-id <id> --decision proceed --operator-text "<verbatim>"
uv run gz handoff authorize --handoff <path> --session-id <id> --operator-text "<verbatim>"  # deprecated alias for `decide`
uv run gz handoff archive --older-than 30d --dry-run  # preview move-not-delete retention
uv run gz handoff archive --older-than 30d            # move eligible handoffs into archive/
uv run gz handoff archive --handoff <path>            # move one named handoff aside (RP-12 rulings 291, 292)
```

When a control-plane cut is classified by cause (drydock RO-1 and RO-7), a
clause answering one recorded incident is special cause. Only a recurring
failure earns a rule, and the citations must pass the recurrence check
(threshold in `data/recurrence_threshold.json`, records a session lease apart):

```bash
uv run gz insights recurrence <insight-ts> '#<N>' '#<M>'   # exit 0 met, 3 not met
```

The ARB receipt store carries the sibling retention verb (GHI #594), on the same
move-not-delete shape and the same `--older-than` grammar. A receipt cited in the
ledger is never relocated — receipt ids are the canonical Heavy-lane attestation
evidence, so a citation must keep resolving:

```bash
uv run gz arb archive --older-than 30d --dry-run  # preview; reports the cited-skip count
uv run gz arb archive --older-than 30d            # move eligible receipts into archive/
```

**Resuming requires an operator ruling, at every freshness level (GHI #574).**
This is an agent obligation, not a mechanism: the resume gate that refused
mutating tool calls was retired 2026-08-15 (operator ruling — a handoff is an
advisor, not a gate-keeping nanny), and `.claude/hooks/handoff-resume-gate.py`
no longer exists. Book the ruling with `gz handoff decide`. It is an
**acknowledge-and-decide transit**, never a completion attestation
(ADR-0.0.33 § Alternatives; GHI #757) — `pause`, `hold`, and `revert` are
equally bookable, and `--set-aside` records any advised step the ruling
declines. Staleness escalates *re-verification depth*, never the
authorization requirement:

- `Fresh` (<24h) — present the advised steps, obtain the ruling, book it. Fresh
  shortens verification; it never converts an advisory into a license.
- `Slightly stale` (24-72h) resume with explicit verification.
- `Stale` (>72h) or `Very stale` (>7d) require human re-validation before proceeding.

---

## Workflow: Parity Maintenance Against AirlineOps

**When:** Weekly cadence, before pool ADR promotion, or after canonical governance changes in AirlineOps.

Filter rule:

- Apply the [Parity Intake Rubric](parity-intake-rubric.md) to each candidate import before implementation.

1. Resolve canonical root deterministically and fail closed.

```bash
test -d ../airlineops && test -d .
```

2. Run parity-scan ritual checks.

```bash
uv run gz cli audit
uv run gz check-config-paths
uv run gz adr audit-check ADR-<target>
uv run mkdocs build --strict
```

3. Write dated reports.

- `docs/proposals/REPORT-airlineops-parity-YYYY-MM-DD.md`
- `docs/proposals/REPORT-airlineops-govzero-mining-YYYY-MM-DD.md`

4. Convert each `Missing`, `Divergent`, or high-impact `Partial` item into tracked ADR/OBPI follow-up.

Compatibility note:

- `gz-adr-create` is canonical in gzkit.
- `gz-adr-manager` is retained as a legacy alias for cross-repository parity.

---

## Workflow: Skill Maintenance and Deprecation Operations

Codex delivery repairs follow the same canonical-source and sync path. The
[interim parity record](codex-interim-parity-2026-09-12.md) distinguishes rendered
files, native registration, hook trust, and observed execution. Full lifecycle
and pipeline parity remains owned by `ADR-pool.vendor-alignment-codex`.

**When:** Weekly hygiene cadence, before ADR closeout touching skills, or when deprecating/retiring any skill.

Skill shortcuts for agent and skill infrastructure:

- [`/gz-agent-sync`](../user/skills/gz-agent-sync.md) — synchronize generated control surfaces and skill mirrors after updates
- [`/gz-cli-audit`](../user/skills/gz-cli-audit.md) — audit CLI documentation coverage and headings

1. Run lifecycle audit with explicit cadence threshold.

```bash
uv run gz skill audit --json --max-review-age-days 90
```

2. If stale review findings exist, update canonical `.gzkit/skills/*/SKILL.md`:

- set `last_reviewed` to current review date,
- confirm `owner` remains accurate,
- re-run audit until stale findings are zero.

3. If a skill is `deprecated` or `retired`, ensure metadata evidence is present:

- `deprecation_replaced_by`
- `deprecation_migration`
- `deprecation_communication`
- `deprecation_announced_on`
- `retired_on` (retired only)

4. Sync mirrors from canonical source of truth.

```bash
uv run gz agent sync control-surfaces
uv run gz skill audit
```

Rules:

- Canonical `.gzkit/skills` is authoritative; mirrors are derived artifacts.
- Do not deprecate/retire without communication and migration evidence.
- Do not bypass stale review failures; they are blocking policy failures.

---

## Foundation-Triage Planning Workflow

Run foundation triage before committing to a foundation increment, especially
when multiple Draft/Proposed foundations compete for the next sprint.

**Trigger:** Operator invokes `/gz-foundation-triage` in Claude Code.

**Procedure:** The skill executes a three-step triage:
1. Mechanical pre-pass gathering all in-flight foundations with governance-signal counts
2. Cognitive pass — agent reads each candidate, classifies severity
3. Deterministic rendering — ranked report delivered as markdown

**Acting on results:**
- `urgent` severity → prioritize this quarter
- `next-quarter` → queue for planning
- `latent` → leave in backlog

**Constraints:**
- The skill output is diagnosis only — it does NOT modify any ADR or ledger
- Promotion remains a manual decision: `gz adr promote ADR-pool.<slug> --kind feature --semver X.Y.Z` (the `foundation` kind is closed to new authoring by ADR-0.34.0)
- Do not run foundation triage as a commit gate; it is on-demand

**Cross-reference:** Operator runbook `§ Foundation Triage`, manpage `foundation-triage.md`

---

## Workflow: Git Sync Ritual

Use [`/git-sync`](../user/skills/git-sync.md) for the repository sync ritual. The skill states what every flag runs and which command each moment uses; the routine sync is:

```bash
uv run gz git-sync
uv run gz git-sync --apply
```

### Append-only JSONL conflicts

`.gzkit/ledger.jsonl` and its sibling JSONL surfaces are appended to by the
runtime every session, so two clones in flight conflict over disjoint tail
additions. `gz git-sync --apply` registers a merge driver
([`gz ledger merge-driver`](../user/manpages/ledger-merge-driver.md)) that
reconciles them as a timestamp-ordered union, so the ritual no longer forces a
hand-edit of the ledger — the action `AGENTS.md` § Behavior Rules prohibits.

### Correcting an erroneous ledger row

The same prohibition that forbids hand-editing a conflicted ledger forbids
editing out a row recorded in error, so corrections are appended forward
([`gz ledger correct`](../user/manpages/ledger-correct.md)). One verb covers
every event type: a wrongly-started pipeline, a TASK blocker whose reason the
operator has since resolved, a factually-false evidentiary row. It generalizes
the port ADR-0.0.71 declared, whose first adapter was
[`gz obpi repudiate`](../user/manpages/obpi-repudiate.md).

Three dispositions, and the split is load-bearing. `void` says the row records
something that was not true, and no reader may count it — state derivation or
evidence audit alike. `discharged` says the row was TRUE when written and its
condition has ended, so it leaves the liveness reading but stays evidence.
`reinstated` clears a prior correction and is the only way to undo one.
Corrections compose by last-correction-wins, the netting rule
`obpi_parked`/`obpi_unparked` already use.

Operator-gated on ADR-0.0.71 Boundary Invariant 1's terms: `--attestor` and
`--reason` are required and fail closed when empty. A subject reference that
matches no row is refused and writes nothing.
[`gz ledger corrections`](../user/manpages/ledger-corrections.md) is the census
of what is currently in force.

Registration is per-clone (git reads a driver command from local config, which
cannot be committed) and idempotent, so it self-heals on any clone that
predates it. When the driver exits 1 a side did more than add rows — an ancestor
row was edited or removed, a row carries no sortable `ts`, or the ancestor was
already out of ts order — and the conflict is left for you deliberately. An
addition never lands there, wherever in the file it sits (GHI #1075). Resolve it
as a timestamp-ordered union; never append one side to the other.

Rules:

- No `--no-verify`.
- No force push.
- Keep governance docs, runbook, and command references synchronized in the same change set.

---

## Workflow: Readiness-Driven Design

Use [`/gz-state`](../user/skills/gz-state.md) to query artifact relationships and readiness state, or [`/gz-validate`](../user/skills/gz-validate.md) to validate governance artifacts against schema rules.

```bash
uv run gz readiness audit
uv run gz readiness audit --json > docs/proposals/AUDIT-agent-readiness-gzkit-YYYY-MM-DD.json
```

Use readiness as a design input, not a one-time score:

1. Run `gz readiness audit` before parity extraction or major governance edits.
2. Cross-check findings against [`docs/user/reference/agent-input-disciplines.md`](../user/reference/agent-input-disciplines.md) and record which discipline/primitive each gap maps to.
3. Capture a dated audit artifact in `docs/proposals/`.
4. Convert the top three gaps into tracked ADR/OBPI follow-up work.
5. Use Gate 2 (TDD) and Gate 4 (BDD) evidence as primary inputs for acceptance/evaluation improvements.
6. Re-run readiness after implementation and record score delta in the same proposal.
7. Only claim maturity improvements when quality gates (`gz check`) also pass.

---

## Quick Governance Checklist

### Before starting OBPI work

- [ ] `uv run gz status --table`
- [ ] `uv run gz adr status ADR-<X.Y.Z> --json`
- [ ] Brief scope and acceptance criteria reviewed
- [ ] Existing handoff reviewed if present
- [ ] No Tier C dependency introduced without ADR authorization ([Storage Tiers](storage-tiers.md))

### Before requesting ADR closeout

- [ ] `/gz-obpi-sync ADR-<X.Y.Z>` complete
- [ ] `/gz-adr-sync ADR-<X.Y.Z>` complete
- [ ] `uv run gz adr audit-check ADR-<X.Y.Z>` passes
- [ ] `uv run gz closeout ADR-<X.Y.Z> --dry-run` reviewed
- [ ] No unaudited tier escalation (Tier A/B to C requires Heavy-lane ADR)

### After closeout

- [ ] `uv run gz attest ADR-<X.Y.Z> --status completed`
- [ ] `uv run gz audit ADR-<X.Y.Z>`
- [ ] ADR-level receipt emitted
- [ ] `/gz-adr-sync` run

---

## Persona Design Principles

Persona is a governed control surface stored in `.gzkit/personas/` (ADR-0.0.11). Agent identity framing mechanistically affects which behavioral clusters activate during inference — it is engineering, not decoration.

**Three operator-relevant principles:**

1. **Don't claim expertise — frame behavioral identity.** Generic expert personas ("You are an expert X developer") decrease accuracy by 3.6pp (PRISM study). Instead, describe values, craftsmanship standards, and relationship to the work.
2. **Traits compose orthogonally.** Multiple behavioral traits combine without interference (PERSONA/ICLR 2026). Design persona frames as composable trait specifications with structured YAML frontmatter, not monolithic character descriptions.
3. **Virtue-ethics framing over prohibition lists.** Frame positive behavioral identity (curiosity, thoroughness, craftsmanship) rather than listing what NOT to do. The model infers a complete persona from the identity frame — prohibitions imply inclination.

### Trait Composition Rules

Traits compose by orthogonal concatenation — each trait activates an independent
behavioral dimension without interfering with existing traits.  The canonical
composition operation is implemented in `src/gzkit/personas/__init__.py` and follows this
deterministic template:

```text
[grounding text verbatim]

You are {trait-1}: {description from Behavioral Anchors}

You are {trait-2}: {description from Behavioral Anchors}

What this persona does NOT do:
- {anti-trait-1}: {description from Anti-patterns}
```

**Composition rules:**

1. **Grounding first.** The `grounding` field is emitted verbatim as the opening
   behavioral anchor — it sets the persona's relationship to the work.
2. **Traits in declaration order.** Each trait from the `traits` list is emitted
   as `You are {name}: {description}` when a `## Behavioral Anchors` section
   provides a description, or `You are {name}.` otherwise.
3. **Anti-trait suppression.** Anti-traits are collected under `What this persona
   does NOT do:` with descriptions from the `## Anti-patterns` section when
   available.  Anti-traits define behavior that is actively suppressed — not
   merely absent.
4. **Conflict rejection.** If two traits conflict (e.g., "move-fast" vs
   "meticulous"), the anti-trait mechanism rejects the conflicting trait at
   validation time rather than attempting runtime resolution.
5. **Determinism.** Two implementers given the same persona file MUST derive the
   same resulting persona frame.  No randomness, no ordering heuristics.

**Exemplar:** `.gzkit/personas/implementer.md` exercises all composition rules
with four traits and three anti-traits.

**Full research synthesis:** [`docs/design/research-persona-selection-agent-identity.md`](../design/research-persona-selection-agent-identity.md)
**Governing ADR:** ADR-0.0.11 — Persona-Driven Agent Identity Frames

---

## Instruction Files

`AGENTS.md`, `CLAUDE.md`, and `.gzkit/rules/*.md` MUST conform to the map-not-encyclopedia shape contract (ADR-0.0.54). These files are maps of binding bullets, structured tables, and canonical links — not encyclopedias of rationale prose, worked examples, or anti-pattern catalogs.

Shape enforcement: `uv run gz validate --agents-md-map-conformance`

Recovery: `/gz-context-diet` (or `uv run gz chores show instructions-files-diet`) lifts prohibited shapes to `docs/governance/` expansion docs behind one-line pointers.

Prohibited shapes in any instruction file:
- Multi-paragraph rationale prose (paragraph > 5 lines without binding-bullet anchor)
- Subsections titled "Anti-patterns", "Worked example", "Rationale", or "Why X is canon"
- "Why X is canon" blockquote codas
- Narrative pedagogical sections
- Operative-claims expansions restating rules already stated as binding bullets

## Reference Links

- [State Doctrine — Three-Layer Model and Authority Rules](state-doctrine.md)
- [Storage Tiers Reference — Three-Tier Storage Model](storage-tiers.md)
- [GovZero Charter](GovZero/charter.md)
- [ADR Lifecycle](GovZero/adr-lifecycle.md)
- [Audit Protocol](GovZero/audit-protocol.md)
- [Agent Readiness Audit Template](GovZero/audits/AUDIT-TEMPLATE-agent-readiness.md)
- [Agent-Era Prompting Summary (Nate B. Jones)](GovZero/agent-era-prompting-summary.md)
- [Agent Input Disciplines: Practitioner Reference](../user/reference/agent-input-disciplines.md)
- [Gate 5 Architecture](GovZero/gate5-architecture.md)
- [Layered Trust](GovZero/layered-trust.md)
- [Session Handoff Obligations](GovZero/session-handoff-obligations.md)
- [Staleness Classification](GovZero/staleness-classification.md)

## Big-picture report publication

After an operator initiates `gz-big-picture`, `gz report publish` preserves the
assessment and records its fingerprint in the configured ledger. Consult the
[publication manpage](../user/manpages/report-publish.md) for retry and retained-history behavior.
