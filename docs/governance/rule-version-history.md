# Rule Version History (lifted)

Verbatim version-history chains lifted out of `.gzkit/rules/**` by the
`instructions-files-diet` chore on 2026-08-02, under the operator ruling
*"rule on the surface-weight ceiling: do the diet pass"*.

**Why these moved.** `.gzkit/rules/skill-surface-sync.md` § Non-negotiable
rules specifies the marker shape as *"a visible `> **Rule version:** `X.Y.Z``
block quote with a one-sentence rationale."* Accumulated multi-version chains
had grown to 6–29 lines each on the per-turn surface, exceeding the contract
they were written against. Each rule now carries its current-version rationale
plus a pointer here; the chains below are the lifted text, unedited.

**Nothing binding moved.** Only narrative provenance is here. Every binding
bullet, invariant, and table stayed in its rule — per the chore's own
anti-pattern guard, *"lighter ceremony is not a tradeoff axis."*

## `governance-core.md`

### Retired 2026-09-17 at version `0.15.0` — folded into root `AGENTS.md`

Operator ruling (verbatim): *"i am not sure why we have this as an additional file? why not just place this in AGENTS.md?"* … *"it all seems pretty ad hoc, do option A"* (GHI #921, `instructions-files-diet`). The rule was global (`paths: "**/*"`): Claude loaded it at launch every session, and Codex never received it because global rules are excluded from the nested `AGENTS.md` fan-out. Operator Doctrine names root `AGENTS.md` the sole rendered AgentContract for every harness, so a universal rule belongs there. Landed as corpus entries under attestation (`gz content remember` → `compose` → `commit`, attestation text the ruling above): illustrative values, verb resolution and `adr-status` regeneration in § Governance doctrine surfaces; externally-authored output in § Behavior Rules; attested-REQ retirement in § OBPI Acceptance Protocol; withdraw/repudiate in § Gate Covenant. Duplicates of `AGENTS.md` left with the rule (read AGENTS.md first; `uv run`; Gate 5; sacrosanct attestation; manual ledger edits; defects tracked). The six-step OBPI workflow order stays in `governance_runbook.md`. Rationale remains at [Governance Core — Rationale](governance-core-rationale.md). The rule's own stray corpus row (`.gzkit/corpus/.gzkit/rules/governance-core.md.jsonl`) was retired the same day. Final version note, verbatim:

> **Rule version:** `0.15.0` — § Operator-doc verb resolution scope widened to the surfaces an agent executes from: chore docs (`.gzkit/chores/**/*.md`, `proofs/` excluded), `.gzkit/rules/**/*.md` and root `AGENTS.md` (GHI #1006). Version history lifted to [Rule Version History](#governance-coremd); worked examples and measured instances lifted to [Governance Core — Rationale](governance-core-rationale.md). This rule is scoped `**/*` and loads on every edit, so narrative is the most expensive thing it can carry.


Lifted at version `0.8.0` (rule now at `0.8.1`).

> **Rule version:** `0.8.0` — adds the instruction-source boundary to
> § Non-negotiable rules. gzkit's canon carried NO prompt-injection or
> untrusted-content doctrine at any surface: the only such rule in force came
> from the Claude Code harness, so adopters on the `.agents/`/`.github/`
> mirrors ran governed agents with no boundary at all. Doctrine at
> `docs/governance/untrusted-content.md` (Claude Opus 5 System Card § 5.2).
> Prior `0.7.0` — extended § Operator-doc verb resolution to bind
> `docs/user/manpages/<verb>.md` filename references, not only `gz <verb>`
> strings (GHI #532). 174 references to a non-existent `gz-<verb>.md` manpage
> convention had accumulated across 60 briefs/skills/docs with no gate catching
> them; `audit_manpage_alignment` (under the same `--cli-alignment` flag) now
> fail-closes on the `gz-` prefix, terminal briefs exempt. Prior `0.6.0` —
> repointed § Required workflow order step 5 off
> `gz gates`, which announces its own deprecation at runtime, onto <!-- deprecated-verb-ok: version history records the repoint, does not prescribe it -->
> `gz closeout --dry-run` (GHI #705). The rule prescribed a retired verb on the
> only rule scoped `paths: "**/*"` — loaded on every edit in every session — so
> an agent following it literally was routed onto a deprecated surface with no
> signal that the correct move was a different verb. The inverse of
> `tool-skill-runbook-alignment.md` Invariant 2 is now mechanical:
> `gz validate --deprecated-verb-prescription` fails closed on any governed
> surface that prescribes a deprecated verb. (Entries `0.5.0`–`0.3.0`
> condensed 2026-08-02 to seat `0.8.0` under the surface-weight ceiling; full
> text in git history.) Prior `0.5.0` — reconciled two bullets that
> contradicted AGENTS.md (Pass A rows 14/16): the defect-tracking bullet named
> the exact `gh issue create` and raw-jsonl invocations Always #13/#11 forbid,
> and the Gate-5 bullet carried a lane conditional collapsed at ADR-0.0.36.
> Prior `0.4.0` — withdraw-vs-repudiate disambiguation (ADR-0.0.71): repudiate
> reverses a completion, withdraw is permanent retirement. Prior `0.3.0` —
> enshrined the canon-owner human-attestation directive.


### Lifted 2026-08-29 at version `0.13.0` (rule now at `0.14.0`)

Second diet pass under GHI #921, operator ruling *"we are compressing everything and anything that the agent can consume"*. The `0.9.0`–`0.13.0` chain below is the lifted text, unedited. Bullet narrative from the same pass lives in [Governance Core — Rationale](governance-core-rationale.md).

Prior `0.12.0` — the MD-values bullet's remaining carve-out is **measured rather than assumed** (operator ruling 2026-08-16). It had named the advisory scorecard's classification cells as an open defect awaiting the same treatment the campaign pointer got; measurement said otherwise, and the bullet now records the result instead of the assumption. That instance has ONE parser rather than two, written defensively against failures it already survived (rows 22/27/52 carry `\|` inside code spans, which a naive split once dropped — *"a three-row undercount that looks exactly like a correct answer"*), its Summary roll-up already fenced against its own rows, and **zero silent dropouts across 118 rows**. Migrating it would separate each verdict from its justifying rationale and leave JSON + prose + a fence where one parser suffices. The residual — a malformed Score cell leaving a row invisible to every count, which `_summary_drift_errors` cannot catch because correcting the Summary moves both numbers together — is closed by `_silent_dropout_errors` in the same validator as its siblings. The operative lesson is the asymmetry: *unavoidable* is a claim requiring evidence, and the two instances measured differently. Prior `0.11.0` — the campaign-`Status:` carve-out is **discharged, not merely restated** (operator ruling 2026-08-16, *"move ACTIVE out of prose into JSON"*). The bullet had named campaign `Status:` as a place where prose *"is unavoidably the state"* — and unavoidable was wrong: `data/active_campaign.json` now declares which plan governs, `scripts/session_orientation.py` and `gzkit.knowledge.generate` both read it, and the `^Status:\s*\*\*ACTIVE` regex is gone from production. It had been maintained in two copies on opposite sides of the wheel boundary, over text one character from ambiguity — every superseded edition reads `**SUPERSEDED — was ACTIVE**` and missed only because ACTIVE is not adjacent to the asterisks, so `**ACTIVE (superseded)**` would have silently flipped the governing plan of the whole repository. The banner survives as a restatement, held in agreement by `tests/governance/test_active_campaign_registry.py`, which also fails closed on an edition the registry does not declare — the property neither prior shape had, since a hardcoded pointer and a prose scan both fail silently. Scorecard classification cells remain the open instance. Prior `0.10.0` — adds § Non-negotiable rules bullet: **a value in a Markdown doc is illustrative, never authoritative** (operator ruling 2026-08-16, verbatim: *"we should never allow a hard-coded value in an md doc to be anything other than illustrated lest some rg/grep finds it and gets confused"*). Grounded in a measured instance, not a principle: `.gzkit/rules/pythonic.md` carries `Modules <=600` while the execution authority is `.gzkit/rules/complexity-thresholds.json`, read by `chores/module-sloc-cap-radon/check_module_size.py:56` — whose own docstring calls the 600 *"the drift"*. A 2026-08-16 census against the prose number counted **51** oversized modules that **no gate rejects**, and an agent proposed a census box against an authority the codebase does not enforce. The failure is `rg`-shaped: a number in prose is indistinguishable from a number that binds, so the next reader adopts whichever they find first. Prior `0.9.0` — scopes the instruction-source boundary to **externally-authored** content and carves out operator-authored repo canon. As written in `0.8.0` the bullet was unscoped, and it sat in a **Non-negotiable** section of the only rule scoped `paths: "**/*"` — loaded on every edit in every session — where it contradicted two operator-verbatim canon bullets: `AGENTS.md:342` (*"GHIs are AUTHORIZED for direct repair, always … the GHI is the work order and the receipt"*) and `AGENTS.md:338` (the campaign plan *"rules every session"*). A GHI body is tool output; a campaign plan is file content. One rule mandated autonomous execution, the other suspension, for the two most common session decisions in the repo, and neither side had a mechanical arm (`docs/governance/untrusted-content.md` § Relationship to the hook layer: *"A mechanical incoming-data probe … remains unbuilt"*). Surfaced as blocking rows R18/R19 of the 2026-08-09 `control-surface-rule-conflicts` Pass A walk, whose own session was the worked example — it acted on GHI bodies, a `CHORE.md` workflow, and a checker's remediation instruction without an operator ruling on any. The threat model is external content, not canon the operator authors; scoping preserves every bit of the defense while restoring the direct-repair path. Prior `0.8.1` — adds the instruction-source boundary to § Non-negotiable rules (`0.8.0`); prior version history lifted to [Rule Version History](#governance-coremd).

### Lifted 2026-09-13 at version `0.14.0` (rule now at `0.15.0`)

> **Rule version:** `0.14.0` — diet pass under GHI #921 (operator ruling 2026-08-29, *"we are compressing everything and anything that the agent can consume"*). Version history lifted to [Rule Version History](#governance-coremd); worked examples and measured instances lifted to [Governance Core — Rationale](governance-core-rationale.md). Binding rules unchanged; this rule is scoped `**/*` and loads on every edit, so narrative is the most expensive thing it can carry.

<!-- gz-validate-skip: command-shape -->
`0.15.0` widens § Operator-doc verb resolution to chore docs, rules and root `AGENTS.md` (GHI #1006). `gz-chore-runner` Step 5 has an agent follow a CHORE.md, and rules and the root contract load into every session, yet none was scanned: measured 2026-09-13, 8 unresolvable `gz` chains stood in 4 chores (`complexity-reduction-xenon` still named `gz complexity-advise` after the verb landed as `gz complexity advise`); rules and `AGENTS.md` carried 0. `audit_manpage_alignment` now reads the same enumeration rather than a copy of it.

## `cli.md`

Prior `0.9.4` banner: *"§ Help Text Requirements bounds each option's help string at 80 characters, the length the parser audit enforces, where it had said lines (operator, 2026-11-27: "a")."* Superseded 2026-11-27 by `0.9.5`: the help-path rule names its lazy-import carve-out (GHI #1411).

Prior `0.9.3` banner: *"§ Exit Codes states the specification's return-an-int handler boundary in place of `sys.exit(code)`, under the operator's "fix what is stale" (2026-11-08)."* Superseded 2026-11-27 by `0.9.4` (operator: *"a"*): § Help Text Requirements said *"lines ≤ 80 chars"* while `tests/test_help_text_completeness.py::test_help_text_under_80_chars` (REQ-0.0.4-04-04) bounds each option's whole help string, the stricter reading enforced since 2026-03-24. The rule now states what the test enforces. The operator kept the limit itself (*"we'll keep it"*) after a 106-character `--auto-add` help failed CI on 13ca8167d.

Prior `0.9.2` banner: *"version narrative lifted to Rule Version History; binding rules unchanged."* Superseded 2026-11-08 by `0.9.3` under the operator's *"fix what is stale"*: § Exit Codes said *"Use `sys.exit(code)`"* while the specification's § CLI Boundary Pattern has the handler return an `int`, and `gzkit.cli.main` returns a typed error's `exit_code`.

### Lifted 2026-09-17 at version `0.8.1` (rule now at `0.9.0`)

Diet pass under GHI #921 (operator: "A" on the full before/after, 11,949 B → 6,893 B). Binding rules unchanged. Lifted verbatim as dated records — the `0.8.1` note, the 2026-08-22 shape measurements, the lane-vs-route quotations and the `8d9e09a4` worked example:

> **Rule version:** `0.8.1` — the manpage-filename pointer now names `AGENTS.md` § Governance doctrine surfaces, where the verb-resolution rule lives since `governance-core.md` was folded into the root contract (2026-09-17, GHI #921). `0.8.0` — § Flag Conventions realigned to the canonical specification's § Output Modes and § Verbosity Levels: `--verbose` enables INFO-level logging (this row said "Debug output", the drift the adapter's level map had copied) and `--debug` is listed, and errors reach stderr in every mode; `0.7.0` and prior are lifted to [Rule Version History](#climd).

- The count of depth-1 leaf commands may not increase — the specification prescribes `<group> <command>`; 35 of 136 leaves are bare root verbs, so the existing set is waived shrink-only and new commands take a noun.
- No subcommand may share its verb with a bare root command — 13 shadow today (`gz adr status` vs `gz status`, `gz cli audit` vs `gz audit`). Repetition itself is correct: `list` recurs 7× under different nouns and collides with nothing.
- A noun may not be registered in both singular and plural form — exactly one pair today (`gz flag` group vs `gz flags` leaf).
- New root commands may not hyphenate a noun-verb pair — 6 exist (`register-adrs`, `check-config-paths`, `permitted-entry`, `migrate-semver`, `test-shape`, `git-sync`); subcommands are the mechanism the hyphen is standing in for.
- Every leaf command declares --json or carries a waiver with rationale — 63 of 136 lack it, and nine groups disagree with themselves: `gz adr emit-receipt` has none while `gz obpi audit` does, though both emit structured governance evidence.
- A parser node is a leaf or a group, never both — exactly one node violates this (`gz mx` carries a handler and subcommands), so the state is either a deliberate default-subcommand or an accident, and nothing records which.
- Building the gz parser tree may not import handler-only dependencies — every `gz --help` pays what the parser tree imports (GHI #180). Guarded by `tests/cli/test_help_path_imports.py`.
- A new subcommand satisfies all seven coupled obligations in the authoring patch — the set is enumerated at § Adding CLI Features — New Subcommand, and the validators named there win any disagreement with the list. Measured 2026-08-22: three surfaces described the set as 3, 4 and 1 obligations against 7 that fail closed (GHI #854).
- User-facing output passes through the formatter, never console.print directly — 1,230 sites bypass it against one `OutputFormatter`. This is the precondition for the `--json` rule above, not a sibling of it: a `--json` flag on a command whose body prints human text is green while blind.

Two further specification rules are scored **Judgment** and are deliberately absent from this list — mandatory-target-as-positional (no surface models "target"; the available proxy grades by shape) and one-verb noun groups (no surface models intent-to-extend). They live in the canonical specification; see the scorecard for why neither is mechanizable.

**Lane is not route. A GHI-tracked defect repair routes DIRECT even when it adds a CLI surface** — `AGENTS.md` § Operator Doctrine, verbatim: *"GHIs are AUTHORIZED for direct repair, always… A GHI-tracked defect repair routes to direct fix (`fix(<scope>): <summary> (GHI #N)`, close citing the commit SHA) regardless of the 'OBPI ceremony required when ANY hold' criteria below; those criteria gate planned ADR work, not defect repair. Never spin up an ADR or OBPI merely to discharge a GHI."* Reaffirmed 2026-09-06: *"'may add a CLI surface' alone does not require new ADR/OBPI ceremony: GHI-tracked corrections are authorized for direct repair."* The IRON LAW makes this more than a preference — only the operator initiates OBPI work, so an agent that read the un-carved sentence literally could not proceed by either route. Heavy lane still binds the **gates** the repair must clear (§ New Subcommand's seven obligations, `gz cli audit` exit 0); it never converts the repair into OBPI ceremony.

> `gz cli audit` does **not** adjudicate this. It audits a flag's *documentation* — that the flag is named in its manpage (GHI #350) and that the usage line's required/value-taking claims match the parser (GHI #693) — and exits 0 with full cross-coverage regardless of a new flag's **lane**. Its green is evidence about docs, never about lane assignment. Its green is not evidence of correct lane assignment.

**What this list cannot cover.** These seven are enumerable because they are fixed per verb. They are not the coupled surface of a change that also alters a *format* — a consumer reading a document body, a test asserting against prose, a fixture keyed on a schema shape. `8d9e09a4` is the worked example: relocating the settled-ruling corpus updated every per-verb surface in one commit and still left `test_settled_ruling_integrity` reading a section that had become a pointer, caught by the suite at push time. Front-loading this checklist collapses the reactive loop for **verb registration**; it does not make a **format** change safe, and treating it as though it does would build a false floor.


### Lifted 2026-09-17 at version `0.8.0` (rule now at `0.8.1`)

Patch: the pointer to `governance-core.md` § Operator-doc verb resolution now names `AGENTS.md` § Governance doctrine surfaces, the clause's home since the rule was folded into the root contract (GHI #921). No other change.

Lifted at version `0.7.0` (rule now at `0.8.0`).

> **Rule version:** `0.7.0` — GHI #1001 (operator ruling 2026-09-13, *"Keep 2; fix the labels"*): code 2 in § Exit Codes is relabelled Usage or System/IO, because every parse error exits 2 by attested REQ-0.0.4-02-03 while this table and the shared epilog called 2 System/IO alone; `0.6.0` and prior are lifted to [Rule Version History](#climd).

Lifted at version `0.6.0` (rule now at `0.7.0`).

> **Rule version:** `0.6.0` — operator ruling 2026-09-06 carves the GHI direct-repair exception into § Adding CLI Features, which had read as though every contract-bearing CLI change requires OBPI ceremony and so contradicted `AGENTS.md` § Operator Doctrine; `0.5.1` and the superseded `0.5.0`–`0.3.1` chain are lifted to [Rule Version History](#climd). Scoped `src/gzkit/commands/**`, this rule loads on every CLI-command edit, so narrative is the most expensive thing it can carry.
>
> _Prior `0.5.1`:_ diet pass under GHI #921 (operator ruling 2026-08-30, *"do 3, 4, and 5"*): the superseded `0.5.0`–`0.3.1` version chain is lifted to [Rule Version History](#climd), restoring the one-sentence shape `skill-surface-sync.md` § Non-negotiable rules #2 requires. Binding rules unchanged; scoped `src/gzkit/commands/**`, this rule loads on every CLI-command edit, so narrative is the most expensive thing it can carry.

Lifted at version `0.5.0` (rule now at `0.5.1`).

> **Rule version:** `0.5.0` — § Adding CLI Features — New Subcommand now enumerates all seven mechanically-checked obligations, read out of the validators rather than transcribed from memory. The prior list named four surfaces and omitted three that fail closed: the `config/doc-coverage.json` manifest entry, the handler docstring, and the wielding skill. Measured 2026-08-22 on the `gz handoff rulings` registration — the first full suite run returned **21 failures, every one a deterministic consequence of adding ONE verb**, against a 136s unit tier invoked three times. None was a surprise to the gates; all three were a surprise to the checklist. The gap is not enforcement — every obligation here already fails closed — it is that the pre-flight list disagreed with the post-flight check, so the cheapest surfaces in the repo were discovered by its slowest gate. Scoped deliberately to **per-verb** obligations: § New Subcommand's closing paragraph names what a fixed list structurally cannot catch, so this is not read as a completeness claim. Prior `0.4.0` — GHI #810: links the canonical specification, and adds § Command shape so this file can be scored for real. This rule declared clig.dev as its baseline while the 1,037-line specification elaborating it — `docs/design/cli-standards-v3.md`, named canonical by ADR-0.0.4 (Validated, foundation, heavy) — was cited by that ADR and by **no rule or governance surface**, so the per-turn contract never reached it. Meanwhile this file sat in `data/advisory_scorecard_grandfather.json` pinned at `0.3.1` — pre-ledger debt, never scored. The two facts compound: measured 2026-08-16, every CLI rule with a mechanical arm holds at or near 100% (exit codes, epilogs, manpage coverage, skill alignment) and every rule that is prose only sits at or near 0% (`--json` 73/136, formatter chokepoint 1,230 bypasses, structlog 1 `get_logger`, `--log-file` absent). This edit drops the pin by construction, which per `docs/governance/advisory-rules-audit.md` compels the scoring pass. Prior `0.3.1` — reconciled § Core Principles — Consistency to the mechanism it names, so the audit checks usage-line agreement (`0.3.0`, GHI #693); prior version history lifted to [Rule Version History](#climd).


> **Rule version:** `0.3.0` — reconciled § Core Principles — Consistency to the
> mechanism it names (GHI #693, operator ruling 2026-07-17: this is a
> *correction*, not an enhancement — the rule's promise WAS the audit's declared
> intent). "The audit is the mechanical check" read as a promise that the
> documented flag contract is verified; the audit mechanized *presence* only, so
> a manpage could contradict its parser and ship green — observed live on
> `gz handoff authorize --session-id`, which documented a required flag as
> optional under a fully green `gz check`. The audit now checks usage-line
> agreement (required-ness, value-taking) and the rule says so. The § Adding CLI
> Features caveat also claimed the audit "audits verbs, not flags", which stopped
> being true at GHI #350; scoped it to the lane claim it was actually making.
> Prior `0.2.0` — resolved a self-contradiction and a release-notes
> conflict (Pass A conflict-matrix rows 17 and 25, run 2026-07-16); adds the
> body-level version marker this file never carried. § Adding CLI Features
> declared "New Flag (Additive = Lite Lane)" while § Heavy Lane Trigger, 65
> lines above, named *flags* explicitly as Heavy — and `AGENTS.md` § Lane
> Rules agrees with the latter. Step 5 prescribed hand-authoring release
> notes, the one artifact `changelog-release-notes.md` forbids hand-editing.
> Prior: unversioned since authoring.

### Lifted 2026-10-17 at version `0.9.1` (rule now at `0.9.2`)

The version banner as it stood, lifted verbatim to keep the per-turn banner to its one-sentence rationale (drydock RO-1 act d):

> **Rule version:** `0.9.1` — purpose documentation follows the already-settled planned-work versus direct-GHI route (GHI #1043). Prior history: [Rule Version History](rule-version-history.md#climd); analysis: [CLI architecture](../design/cli-architecture-analysis.md).

## `gate5-runbook-code-covenant.md`

Lifted at version `0.3.0` (rule now at `0.3.1`).

> **Rule version:** `0.3.0` — Movement C family closure, rules arm: the placeholder-output-examples prohibition now states its advisory posture in its own text, with the measurement behind it. Scored **Promotable** on a proposed regex scan; the probe that would have justified building it found zero placeholder tokens in scope and eight legitimate elision lines that a scan would have demanded be edited. Re-scored `Judgment` at `docs/governance/advisory-rules-audit.md` row 49; re-scoring without this text edit would have been laundering (operator ruling 2026-08-08). Prior `0.2.1` — reconciled to ADR-0.0.24/ADR-0.0.36 — attestation is universal and the validation bundle must cite ARB-wrapped invocations (`0.2.0`); prior version history lifted to [Rule Version History](#gate5-runbook-code-covenantmd). Binding rules unchanged.


> **Rule version:** `0.2.0` — reconciled to ADR-0.0.24 and ADR-0.0.36 (Pass A
> conflict-matrix rows 15 and 19, run 2026-07-16). § Do Not scoped attestation
> to "heavy/foundation scope", describing lane branching collapsed at
> ADR-0.0.36 — an agent on a Lite+feature OBPI read it as permission to
> self-close. § Validation bundle prescribed bare commands that emit no ARB
> receipt, making the sequence mechanically unrunnable on the foundation ADRs
> this rule governs (`gz adr emit-receipt` exits 3 on zero receipt citations).
> The same drift was caught and fixed on the skill side at
> `gz-adr-closeout-ceremony/SKILL.md:317`; the rule side was never reconciled.
> Prior `0.1.0` — initial shape conformance pass; renamed prohibited heading
> (OBPI-0.0.54-04).

### Lifted 2026-10-17 at version `0.3.1` (rule now at `0.3.2`)

The version banner as it stood, lifted verbatim to keep the per-turn banner to its one-sentence rationale (drydock RO-1 act d):

> **Rule version:** `0.3.1` — diet pass under GHI #921 (operator ruling 2026-08-30, *"do 3, 4, and 5"*): the superseded `0.3.0`–`0.2.1` version chain is lifted to [Rule Version History](rule-version-history.md#gate5-runbook-code-covenantmd), restoring the one-sentence shape `skill-surface-sync.md` § Non-negotiable rules #2 requires. Binding rules unchanged; scoped `docs/**` and `src/gzkit/**`, this rule loads on every docs or source edit, so narrative is the most expensive thing it can carry.

## `chores.md`

### Changed 2026-11-26 at version `0.6.7` (plan displays)

Prior `0.6.6` banner: *"§ Correct Evidence says its commands emit no receipt and points attestation evidence to `gz-arb` (GHI #1383)"*. The independent review of GHI #1387 (prompt audit M19) found § Principles' Plan-first row saying to *"Generate or refresh a chore plan"*; `chores_plan` only prints the chore's lane, log path and criteria. The row now says to read the plan `gz chores plan` displays. Binding rules unchanged.

### Changed 2026-11-26 at version `0.6.6` (receipt pointer)

Prior `0.6.5` banner: *"§ Evidence & Attestation's behave example names a tag the features carry, not the absent `@schema`"*. The independent review of GHI #1383 (prompt audit M16) found § Correct Evidence offering bare `gz check --full` and `behave` under an Attestation heading with no receipt caveat; it now says those commands emit no receipt and points attestation evidence to `gz-arb`'s canonical invocations, per `AGENTS.md` § Attestation. Binding rules unchanged.

### Changed 2026-11-08 at version `0.6.5` (stale clauses corrected)

Prior `0.6.4` banner: *"§ Apply Advice typechecks the whole tree, `features/` included (RO-9 tranche 4)"*. The rules validity review (`.gzkit/chores/instructions-files-diet/proofs/rules-validity-D-2026-11-08.md`, clause C19) found § Evidence & Attestation's `uv run behave features/<feature>.feature --tags=@schema` naming a tag no file under `features/` carries; the example now reads `uv run -m behave features/<feature>.feature --tags=@REQ-<X.Y.Z-NN-MM>`, the REQ scenario tag `tests.md` defines (operator, 2026-11-08: *"fix what is stale"*). Binding rules unchanged.

### Changed 2026-10-24 at version `0.6.4`

§ Apply Advice's typecheck step is `uv run ty check .`, dropping `--exclude features`: the operator ruled `features/` into ty's scope at RO-9 tranche 4 (verbatim: *"features in ty scope"*). Binding rules unchanged.

### Changed 2026-10-23 at version `0.6.3`

§ Apply Advice's lint step is `uv run gz lint --fix` in place of `uv run ruff check . --fix`, for the reason `tests.md` `0.27.3` records. Binding rules unchanged.

Lifted 2026-10-11 at version `0.6.0` (rule now at `0.6.1`).

> **Rule version:** `0.6.0` — `.gzkit/chores/` is the authoring source for canonical chores and `src/gzkit/chores/` the generated distribution copy, matching `skill-surface-sync.md` rule 1; damaged-slug recovery is described separately (operator ruling 2026-09-28, GHI #1044). Prior history: [Rule Version History](#choresmd).

Lifted at version `0.3.2` (rule now at `0.3.3`).

> **Rule version:** `0.3.2` — marks this version-history line `deprecated-verb-ok`, matching the precedent already set at [Rule Version History](#choresmd). `0.3.1` repointed § Correct Evidence off `gz gates`, and recording *which* verb it repointed away from made this line the file's only remaining `gz gates` occurrence — so `gz validate --deprecated-verb-prescription`, the checker shipped alongside that repoint under GHI #705, failed the file for describing the fix it shipped. The escape marker exists for exactly this: a line that documents a deprecation rather than prescribing one. Nothing caught it for the same reason `--audits` sat broken — the scope is not in `gz check`. Binding rules unchanged. Prior `0.3.1` — repointed § Correct Evidence onto `gz check` (`0.3.0`, GHI #705); prior version history lifted to [Rule Version History](#choresmd). <!-- deprecated-verb-ok: version history records the repoint, does not prescribe it -->


> **Rule version:** `0.3.0` — § Correct Evidence prescribed `gz gates`, which <!-- deprecated-verb-ok: version history records the repoint, does not prescribe it -->
> announces its own deprecation at runtime; repointed to `gz check` (GHI #705).
> Evidence commands are the one place a retired verb is most costly — the
> operator runs them to *produce* attestation evidence. Enforced going forward
> by `gz validate --deprecated-verb-prescription`. Prior `0.2.0` — bumped under
> OBPI-0.0.21-06 to capture the
> two-surface layout, project-first → package-fallback resolution, and the
> `--explain` / `doctor` / `--chores-layout` surfaces. Prior unversioned
> content treated as `0.1.0`.

### Lifted 2026-09-13 at version `0.3.3` (rule now at `0.4.0`)

> **Rule version:** `0.3.3` — diet pass under GHI #921 (operator ruling 2026-08-30, *"do 3, 4, and 5"*): the superseded `0.3.2`–`0.3.1` version chain is lifted to [Rule Version History](#choresmd), restoring the one-sentence shape `skill-surface-sync.md` § Non-negotiable rules #2 requires. Binding rules unchanged; scoped `src/gzkit/chores/**`, this rule loads on every chore-module edit, so narrative is the most expensive thing it can carry.

`0.4.0` adds § Suppression is not a repair, GHI #999 step 6 (`docs/governance/chore-class-system.md` § Implementation order). It lands with its witness, per operator ruling 2026-09-13 (verbatim *"Static chore check (Recommended)"*): `audit_chore_suppression` reads each registered chore's criteria and CHORE.md command spans, with `tests/governance/test_chore_suppression.py` running it over the live tree in `gz check` and `NC:chore-suppression` proving it catches. The loader's `SHELL_OPERATORS_RE` already refused `&&`, `||`, `|`, `<` and `>` in a criterion, so the audit holds the routes that refusal leaves open: a shell interpreter, whose script can end `; exit 0`, and an exit-forcing flag. A marker hand-written during a run stays advisory, stated in the clause itself.

### Lifted 2026-09-14 at version `0.4.0` (rule now at `0.5.0`)

> **Rule version:** `0.4.0` — adds § Suppression is not a repair (GHI #999 step 6), landed with its witness `audit_chore_suppression` so it never stood as unwitnessed doctrine; prior `0.3.3` lifted to [Rule Version History](#choresmd).

### Lifted 2026-09-19 at version `0.5.1` (rule now at `0.5.2`)

> **Rule version:** `0.5.1` — the full-suite test invocation is `uv run gz test`, the parallel canonical runner; the serial `-m unittest` form is retired (operator ruling 2026-09-18, under GHI #921). Prior `0.5.0`: § Discover Chores adds `gz chores status`, the staleness board that reads every chore's band without running one (GHI #936), and § Plan & Advise drops a `--replace` flag `gz chores plan` never had; prior `0.4.0` lifted to [Rule Version History](#choresmd).

### Lifted 2026-09-28 at version `0.5.3` (rule now at `0.6.0`)

> **Rule version:** `0.5.3` — distinguish Lite chore verification from required full-repository checks and Heavy BDD evidence (GHI #1042).

> **Rule version:** `0.5.2` — the Lite-lane typecheck line is the canonical `uv run ty check . --exclude features` (GHI #921). Binding rules unchanged. (Recovered from `7422e33ab`; the `0.5.3` edit replaced it without lifting it.)

### Lifted 2026-10-17 at version `0.6.1` (rule now at `0.6.2`)

The version banner as it stood, lifted verbatim to keep the per-turn banner to its one-sentence rationale (drydock RO-1 act d):

> **Rule version:** `0.6.1` — § Correct Evidence names `gz check --full` as the full-repository check, since plain `gz check` is the per-change gate (GHI #1191). Prior history: [Rule Version History](rule-version-history.md#choresmd).

## `adr-audit.md`

Prior `0.3.3` banner: *"version narrative lifted to Rule Version History; binding rules unchanged."* Superseded 2026-11-08 by `0.3.4` (operator, *"fix what is stale"*): § Audit sequence step 4's `--evidence-json` example put the receipt IDs under a `receipts` key that `adr_audit.py` never reads and carried no operator words; the IDs now sit inside `attestation_text` after the operator's verbatim words, and the step states that Heavy lane and `foundation` kind fail closed while Lite warns.

Lifted at version `0.2.0` (rule now at `0.2.1`).

> **Rule version:** `0.2.0` — reconciled to ADR-0.0.24 and ADR-0.0.59 (Pass A
> conflict-matrix rows 18 and 19, run 2026-07-16); adds the body-level version
> marker this file never carried, which is how both drifts survived unnoticed.
> § Audit sequence step 2 prescribed bare commands that emit no ARB receipt,
> making step 4 fail closed at exit 3 on every foundation ADR this rule
> governs. § Rules offered only two diagnosis branches, the first of which
> (`author a @covers test`) is the anti-pattern `tests.md` § REQ Scope
> Discipline names for SUPPORT and STRUCTURAL-FENCE REQs. Prior: unversioned
> since authoring.

### Lifted 2026-08-30 at version `0.2.1` (rule now at `0.3.0`)

> **Rule version:** `0.2.1` — reconciled to ADR-0.0.24/ADR-0.0.59 — ARB-wrapped audit commands and per-REQ-kind diagnosis branches (`0.2.0`); prior version history lifted to [Rule Version History](#adr-auditmd). Binding rules unchanged.

### Lifted 2026-09-19 at version `0.3.1` (rule now at `0.3.2`)

> **Rule version:** `0.3.1` — the `unittest` ARB step names the canonical parallel command (`CANONICAL_STEP_COMMANDS["unittest"]`); the serial form it carried is no longer the canonical one and `gz arb validate` flags it. Prior `0.3.0`: scored for real under GHI #921 (2026-08-30). This rule sat in `data/advisory_scorecard_grandfather.json`, pinned at `0.2.1` against a version nobody recorded; the pin is stripped by any edit, so its clauses were re-read and its Coverage Ledger rows added or corrected in the same commit. Prior version history lifted to [Rule Version History](#adr-auditmd). Binding rules unchanged.

### Lifted 2026-10-17 at version `0.3.2` (rule now at `0.3.3`)

The version banner as it stood, lifted verbatim to keep the per-turn banner to its one-sentence rationale (drydock RO-1 act d):

> **Rule version:** `0.3.2` — the receipt example no longer prompts for a human's real name in `--attestor` (operator-identity rule; GHI #921, #1031). Prior `0.3.1` and earlier lifted to [Rule Version History](rule-version-history.md#adr-auditmd). Binding rules unchanged.

## `gh-cli.md`

Lifted at version `0.3.0` (rule now at `0.3.1`).

> **Rule version:** `0.3.0` — reconciled to AGENTS.md § Always #13 (Pass A
> conflict-matrix row 13, run 2026-07-16). § Allowed commands listed
> `gh issue create --label defect` as its first entry, under an allowlist
> heading, in the rule an agent greps for on any `gh` question — affirmatively
> sanctioning the invocation Always #13 forbids, and shipping that instruction
> in the wheel. The `0.2.0` diet pass predates the `/ghi-author` mandate and
> never reconciled to it. The invocation is retained (annotated) rather than
> deleted: it is load-bearing inside `/ghi-author`. Prior `0.2.0` — diet pass
> under GHI #327; compressed cross-repo filing section.

### Lifted 2026-08-30 at version `0.3.1` (rule now at `0.4.0`)

> **Rule version:** `0.3.1` — reconciled § Allowed commands to AGENTS.md § Always #13, annotating the `/ghi-author`-only invocation (`0.3.0`); prior version history lifted to [Rule Version History](#gh-climd). Binding rules unchanged.

### Lifted 2026-09-07 at version `0.4.0` (rule now at `0.5.0`)

> **Rule version:** `0.4.0` — scored for real under GHI #921 (2026-08-30). This rule sat in `data/advisory_scorecard_grandfather.json`, pinned at `0.3.1` against a version nobody recorded; the pin is stripped by any edit, so its clauses were re-read and its Coverage Ledger rows added or corrected in the same commit. Prior version history lifted to [Rule Version History](#gh-climd). Binding rules unchanged.

### Lifted 2026-09-23 at version `0.5.2` (rule now at `0.6.0`)

> **Rule version:** `0.5.2` — the allowed `gh issue close` and `gh release create` examples no longer model a narrative close or a whole-file release body, and the `/ghi-author` mandate is cited where it lives (GHI #921). Prior `0.5.1` and earlier lifted to [Rule Version History](#gh-climd). Binding rules unchanged.

### Lifted 2026-09-27 at version `0.6.0` (rule now at `0.7.0`)

> **Rule version:** `0.6.0` — operator ruling 2026-09-23: § Allowed commands gains `gh issue comment`. `/ghi-author` Step 0 mandates a cross-link comment on a sibling GHI *"at authoring time, not as a follow-up"*, and this allowlist did not carry the verb — so a skill-mandated step was unreachable through the only rule an agent greps on a `gh` question. Measured at GHI #1083, whose cross-link to sibling #1081 went unwritten for exactly this reason. **Binding rules changed: the allowlist widens by one verb.** Prior `0.5.2` and earlier lifted to [Rule Version History](#gh-climd).

### Lifted 2026-09-07 at version `0.5.0` (rule now at `0.5.1`)

> **Rule version:** `0.5.0` — GHI #972 (2026-09-07): adds § Census queries. § Allowed commands sanctioned `gh issue list` by *verb* while the hazard is scoped by *result-set size* — every `gh <noun> list` returns a 30-row page with no truncation marker and exit 0, and the handoff chain's own "re-derive the count" step was that capped command, so a session that noticed a wrong count re-derived `30` with fresh confidence. Scored **Judgment** at row 51c. Prior version history lifted to [Rule Version History](#gh-climd).

### Lifted 2026-09-19 at version `0.5.1` (rule now at `0.5.2`)

> **Rule version:** `0.5.1` — GHI #972 reopened (2026-09-07): two statements in `0.5.0` corrected. The count form printed only `.total_count`, hiding the `incomplete_results` field the same clause required checking — the command now refuses to print a number on an incomplete search. And *"a result whose length equals its `--limit` is a truncated page"* overstated: equality proves nothing either way (`--limit 40` returned 40 against a 40-issue queue, complete), so completeness is UNPROVEN until pagination or an authoritative total establishes it. `0.5.0` added § Census queries under the same GHI; scored **Judgment** at row 51c. Prior version history lifted to [Rule Version History](#gh-climd).

### Lifted 2026-10-17 at version `0.7.0` (rule now at `0.7.1`)

The version banner as it stood, lifted verbatim to keep the per-turn banner to its one-sentence rationale (drydock RO-1 act d):

> **Rule version:** `0.7.0` — operator ruling 2026-09-27 (*"Add reopen to the rule"*): § Allowed commands gains `gh issue reopen`. `/ghi-author` Step 0 requires re-opening a GHI closed in the last 30 days when the same root cause regresses, and this allowlist did not carry the verb, the same unreachable-step gap `0.6.0` closed for `comment`. Measured at GHI #1017, whose regression evidence could not be filed as the skill requires. **Binding rules changed: the allowlist widens by one verb.** Prior `0.6.0` and earlier lifted to [Rule Version History](rule-version-history.md#gh-climd).

## `task-discovery.md`

Prior `0.10.2` banner: *"the coherence-enforced roster and the layer-drift lane claim now match the code (operator, 2026-11-08: "fix what is stale")"*. Superseded 2026-11-13 by `0.11.0` (GHI #1318; operator, *"Demote, keep decorator"*, from demoting `@advances` with the decorator kept, a witnessed rule for when a function must carry it, or retiring it with its registry). The invariant counted four channels while § The Four Channels called `@advances` advisory and expected to be empty, a declared channel with no producer that no witness could report. It now counts three, `@advances` is an optional annotation outside the count, the decorator, registry and readers stay as OBPI-0.0.64-02's REQ-01 and -02 assert, and REQ-03's four-channel taxonomy is amended at the rule's surface. `test_advances_channel_is_asserted_dead_not_assumed_dead` pinned the registry empty and is replaced by `TestAdvancesIsNotCountedAsAChannel`.

Prior `0.10.1` banner: *"version narrative lifted to Rule Version History; binding rules unchanged."* Superseded 2026-11-08 by `0.10.2` (operator, *"fix what is stale"*): the ledger `task_id` channel named eight coherence-enforced event types, `artifact_edited` among them, where `_TASK_WORKLOG_TYPES` holds seven after GHI #947 and GHI #950; § Layer-drift fail-close said Lite warns, where the validator and `gz obpi complete` fail closed on every lane.

### Lifted 2026-09-17 at version `0.9.0` (rule now at `0.10.0`)

Diet pass under GHI #921 (operator: "A" on the full before/after, 13,949 B → 6,527 B). Binding rules unchanged. `paths:` narrowed from `.gzkit/**` and `docs/design/adr/**` to `.gzkit/hooks/**` and `docs/design/adr/**/obpis/**` — the surfaces the channels are written on — so the rule no longer fans into `.gzkit/AGENTS.md` or loads on ledger, corpus, handoff, chore and lock edits. Lifted verbatim as dated records — the `0.9.0` note and the rollout histories:

> **Rule version:** `0.9.0` — GHI #820 (reopened): § Layer-drift fail-close now STATES that drift is contradiction and never shortfall, and binds every consumer to the one predicate that implements it. The carve-out had lived only in a `_crossing_channels` docstring, so a second consumer kept the overturned reading for 19 days. Prior `0.8.0`–`0.5.1` lifted to [Rule Version History](#task-discoverymd). Scoped `src/gzkit/**`, this rule loads on every source edit, so narrative is the most expensive thing it can carry.

> **Three channels are producer-fed; `@advances` is advisory (GHI #752).**
> `ledger`, `commit_trailer`, and `tasks:` are each written by the runtime at the
> moment it knows the attribution — the ledger on the TASK event, the trailer by
> `prepare-commit-msg-task-trailers`, and `tasks:` by `gz task start`
> (`_stamp_brief_task_declaration`). **`@advances` is advisory and expected to be
> empty:** it marks the function an author judges *materially advances* a TASK,
> which no runtime can determine, so it has no producer by construction. Its
> emptiness is asserted rather than assumed
> (`test_advances_channel_is_asserted_dead_not_assumed_dead`) and is **not** a
> defect. Signature (c) compares only OBPIs where two channels carry data;
> `tasks:` populates going forward, from the next minted TASK onward, never
> retroactively.

> **Producer-stamped (GHI #752).** `gz task start` appends the minted TASK to its
> OBPI brief's `tasks:` list via `_stamp_brief_task_declaration` — idempotent,
> accumulating (one TASK per REQ), and a silent no-op when the brief cannot be
> found or written, so attribution never blocks the pipeline. Hand-authoring the
> field stays valid; the stamp exists because the convention alone produced zero
> declarations across the whole corpus.

> **This enforcement was declared and then deferred to OBPI-0.0.64-04 from `0.2.0` until `0.7.0`.** That OBPI's seven REQs never scoped it, so the deferral could never discharge — it named a destination that had not accepted the work, and completed correctly without it. Prefer citing the *check* over citing a work-surface ID: an ID is a promise that goes stale silently when the surface reaches a terminal state on different scope.

> **Auto-stamped (landed under GHI #731).** `.gzkit/hooks/prepare-commit-msg-task-trailers`
> appends a `Task:` line per in-progress TASK on `src/**`/`tests/**` commits; an authored
> **`Task:`** trailer of any form suppresses it. A non-`Task:` trailer does NOT — the hook
> skips only when `has_task_trailer()` is true, and that matches `Task:` specifically.
> Witness status unruled — GHI #752.

**The trailer set is CLOSED (operator ruling 2026-09-01, verbatim *"never"*).** gzkit commits carry `Task:`, `Ceremony:`, and `Eval-feedback-source:` — nothing else. A session-attribution trailer injected by an agent harness (`Claude-Session:` or any successor) is a harness instruction, never repo doctrine: do not author it, and strip it when a harness reminder supplies one. It occurs in zero repo surfaces and is inert to TASK discipline — it neither satisfies nor suppresses `has_task_trailer()` — so this ruling closes a five-session RECURRENCE, not a defect. Measurement and rationale: [Rule Version History](#task-discoverymd) § `0.8.0`. **(Advisory — `gz validate --commit-trailers` requires a `Task:`; it never checks for the absence of an extra trailer.)**

**Consumers MUST share the predicate, never restate it.** `_crossing_channels` (`src/gzkit/commands/validate_task_envelope.py`) is the single implementation; `gz validate --task-envelope-coherence` and `gz task envelope diagnose` both read it. The two previously carried separate spellings, and the diagnostic went on reporting a subset as drift for 19 days after #820 corrected the validator — while the validator's own failure text sends the operator to that view. **(Advisory — `tests/governance/test_task_envelope_coherence.py::TestDiagnoseDriftAgreesWithTheValidator` asserts the two consumers agree; nothing prevents a third consumer from re-implementing it.)**


<!-- lifted-from: .claude/rules/task-discovery.md#task-discoverymd -->

Lifted at version `0.7.1` (rule now at `0.9.0`).

> **Rule version:** `0.9.0` — GHI #820 (reopened): § Layer-drift fail-close now states
> explicitly that drift is CONTRADICTION and never shortfall, and binds consumers to the
> single `_crossing_channels` predicate. #820 corrected the validator on 2026-08-18 but the
> carve-out was recorded only in that function's docstring, so `gz task envelope diagnose`
> kept computing `len({frozenset(s) for s in populated}) > 1` — the overturned
> any-inequality-is-drift reading — for 19 more days. The coupling is not incidental: the
> validator's own failure text sends the operator to the disagreeing view, and the
> diagnostic was the STRICTER side, so it reported drift where the gate reported none and
> invited the falsified attribution #820 exists to prevent. Measured at repair
> (`OBPI-0.35.0-04`): ch3 a strict subset of ch2, ch2 == ch4, validator crossing `[]`,
> diagnostic `drift: True`.

> **Rule version:** `0.8.0` — operator ruling 2026-09-01 (verbatim *"never"*) CLOSED the
> commit-trailer set to `Task:`, `Ceremony:`, and `Eval-feedback-source:`, and corrected the
> auto-stamp's suppression clause. **Why the question kept recurring:** it had been argued
> across five sessions from a 30-day average that straddles a step change, so each session
> sampled a different slice and reached a different answer — the last framing was "the repo
> is 21% consistent (149 of 705)". Measured per-day at the ruling, it is not a consistency
> rate at all: `Claude-Session:` appears in **0 of 26** commits on 2026-08-19, first appears
> 2026-08-20 (`3ac1c7d0`), reaches **7 of 7** on 2026-08-30, and is **0 of 19** across
> 2026-08-31 and 2026-09-01. That is an 11-day window tracking a per-session agent-harness
> reminder, not repo doctrine — `Claude-Session` occurs nowhere in `src/`, `data/`, `docs/`,
> or `.gzkit/rules/`, and is validated and read by nothing. **The "always" option was
> costed and rejected:** 196 of 700 commits in the window are `gz git-sync` ceremony commits
> whose trailers come from the fixed `_SYNC_COMMIT_TRAILERS` constant
> (`src/gzkit/commands/sync.py`), so adopting it would require changing that producer *plus*
> a new validator arm, or it re-drifts the instant the harness setting flips — which the
> window proves it does. Against that, the trailer's only asset is a session URL that
> resolves for one account and ships dead to wheel adopters. The counter-argument was
> recorded rather than suppressed: session forensics is genuinely valuable here, and Layer-2
> session provenance is only ~17% populated (87 of 500 recent ledger rows carry
> `session_id`), so the redundancy case is not airtight — the ruling rests on the harness
> provenance and the producer cost, not on redundancy. **Suppression correction:** the rule
> had claimed since `0.5.0` that "an authored trailer of ANY form suppresses" the
> `prepare-commit-msg-task-trailers` stamp. False — the hook returns early only when
> `has_task_trailer()` is true, and that matches `Task:` specifically. Verified against
> `gzkit.tasks.has_task_trailer`: a `Claude-Session:`-only message returns `False` (stamp
> still fires); `Task:` in either order returns `True`.

> **Rule version:** `0.7.1` — diet pass under GHI #921 (operator ruling 2026-08-30, *"do 1 and 2"*): the superseded `0.7.0`–`0.5.1` version chain is lifted here, restoring the one-sentence shape `skill-surface-sync.md` § Non-negotiable rules #2 requires. Binding rules unchanged; scoped `src/gzkit/**`, this rule loads on every source edit, so narrative is the most expensive thing it can carry.

> **Rule version:** `0.7.0` — GHI #753: `tasks:` schema enforcement is LIVE, and the deferral that promised it is retired. From `0.2.0` this rule declared the check "deferred to OBPI-0.0.64-04" in three places (the channel table, § Convention: Frontmatter `tasks:`, and the `BriefStructure.tasks` field docstring). That OBPI's seven REQs never scoped it — they cover signatures (a)/(b)/(c), `req_atomic`, `gz task envelope diagnose`, the `gz check` join, and a structural fence — so it reached `attested_completed` correctly on its own scope while the deferral became permanent, because nothing couples "X is deferred to Y" to "Y's REQ set contains X". Both arms now ship: `BriefStructure._validate_tasks` on the model path and signature (e) on the corpus path, each delegating to `TaskId.parse` rather than restating the grammar. Latent until #752 made the channel producer-populated; corpus-safe because zero briefs carried a `tasks:` entry at landing. Prior `0.6.0` — GHI #752: the `tasks:` channel is now PRODUCER-STAMPED by `gz task start`, and `@advances` is DEMOTED to advisory. Two of the four channels produced zero keys repo-wide, so Signature (c) compared 7 of 534 OBPIs. The two were not symmetric: `task_start` already resolves the OBPI id when it mints the TASK, so `tasks:` is runtime-known and was merely being asked of an author (the convention that decayed to ~15% on the trailer channel and to 0% here); `@advances` names the function an author judges materially advances a TASK, which no runtime can determine. Narrowing the envelope to `ledger` x `commit_trailer` was rejected — since `0.5.0` the trailer is stamped *from* the ledger, so those two are partly one source and their agreement is partly tautological. A brief-authored `tasks:` restores an independent witness. Prior `0.5.2` — repointed the unruled witness question from GHI #731 (closed) to #752. Prior `0.5.1` — commit-trailer channel is producer-stamped (`0.5.0`, GHI #731); prior version history lifted to [Rule Version History](#task-discoverymd).


> **Rule version:** `0.5.0` — commit-trailer channel is now PRODUCER-STAMPED
> (GHI #731; ~15% authored adherence left Signature (c) skipping 96 of 102
> OBPIs). See § Convention: Commit trailer. Prior `0.4.0` — reconciled to `tests.md`:
> the channels are cumulative-with-a-floor (an `@advances` decorator never
> discharges the `Task:` obligation, GHI #552), and the slug form's `-#<ghi>`
> anchor is optional (operator moratorium 2026-06-01). Prior `0.3.0` — ADR-0.0.64
> closeout reconciliation.

### Lifted 2026-10-17 at version `0.10.0` (rule now at `0.10.1`)

The version banner as it stood, lifted verbatim to keep the per-turn banner to its one-sentence rationale (drydock RO-1 act d):

> **Rule version:** `0.10.0` — diet pass under GHI #921: rollout histories (GHI #752/#753 deferrals, the 19-day `_crossing_channels` split, the trailer-set recurrence measurement) lifted to [Rule Version History](rule-version-history.md#task-discoverymd); `paths:` narrowed from `.gzkit/**` and `docs/design/adr/**` to the surfaces the four channels are written on (`.gzkit/hooks/**`, the OBPI briefs), since the old scope fanned this rule into every `.gzkit` and ADR subtree contract. Binding rules unchanged.

## `pythonic.md`

### Changed 2026-11-28 at version `0.8.3` (GHI #1367 review)

Prior `0.8.2` banner, verbatim: *"§ Size Limits names the witness of "Cite the table": `gz validate --size-limit-citations` (GHI #1367)"*. Superseded the same day, when the issue's independent review found the witness's phrasing list passing natural wordings: the witness now judges by proximity and also reads `README.md`, and § Size Limits says so.

### Changed 2026-11-28 at version `0.8.2` (GHI #1367)

Prior `0.8.1` banner, verbatim: *"the help-path carve-out states what its guard witnesses: `gzkit.commands.common` alone (GHI #1411 review)"*. Superseded when § Size Limits named the witness of "Cite the table, never a number copied from it": `gz validate --size-limit-citations`, widened under GHI #1367 to more phrasings, the governance docs, chores and the AGENTS corpus, with dated history admitted only in an anchored form. Scorecard row 20a scores the clause.

### Changed 2026-11-27 at version `0.8.1` (GHI #1411 review)

Prior `0.8.0` banner, verbatim: *"§ Imports names a third lazy-import carve-out, help-path deferral, which reconciles it with `cli.md`'s help-path rule (prompt-audit M46, operator, 2026-11-25: *"Third carve-out (Recommended)"*; GHI #1411)"*. Superseded the same day: 0.8.0 said the carve-out was "witnessed by `tests/cli/test_help_path_imports.py`", but that guard forbids only `gzkit.commands.common` (`_FORBIDDEN_AT_IMPORT_TIME`), so the rule now says so.

### Changed 2026-11-27 at version `0.8.0` (prompt-audit M46)

Prior `0.7.1` banner, verbatim: *"the mutation engine and the cognitive scorer are now the `gz-mutation-witness` and `gz-mindload` libraries (operator, 2026-11-21: *"they need to migrate as libraries"*)"*. Superseded when § Imports gained the third carve-out, help-path deferral, on the operator's *"Third carve-out (Recommended)"* (GHI #1411).

### Changed 2026-11-21 at version `0.7.1` (the tool extraction)

Prior `0.7.0` banner, verbatim: *"principle 9 and § Size Limits cite the canonical threshold table for function and module size and keep <=300 lines for classes (RP-7 held ruling H2, operator, 2026-11-13: *"A: Cite the table"*)"*. Superseded when the mutation engine and the cognitive scorer are now the `gz-mutation-witness` and `gz-mindload` libraries (operator, 2026-11-21: "they need to migrate as libraries").

### Changed 2026-11-13 at version `0.7.0` (RP-7 held ruling H2)

Prior `0.6.0` banner, verbatim: *"§ Error Handling splits inside the hexagon's walls (values) from outside (`GzkitError`), from the hexagonal specification run (operator, 2026-11-12: "pythonic error rule")"*. Superseded on the operator's *"A: Cite the table"*: principle 9 and § Size Limits carried `<=50 lines/function` and `<=600 lines/module`, a second threshold authority that disagreed with the canonical table in both directions, against `complexity-thresholds.md` § Invariant. Both now cite the table's `lizard_nloc` and `lizard_file_nloc` bands; `<=300 lines/class` stays, because the table carries no class metric. The unreconciled admonition is replaced by the ruling and the enforcement table. Scorecard rows 19 and 20 restated, scores unchanged.

### Changed 2026-11-12 at version `0.6.0` (R&D run hexagonal-specification, disposition row 4)

Prior `0.5.13` banner, verbatim: *"the module-size row names the `gz check` step that enforces the table's band, and § Error Handling names `gzkit.core.exceptions`, under the operator's "fix what is stale" (2026-11-08)."* Superseded on the operator's *"pythonic error rule"*: § Error Handling's one translate-to-`GzkitError` bullet becomes the run's ruling, values inside the walls (domain and handlers), `GzkitError` outside (adapters and the configurator), faults uncaught inside, with `GzkitError`'s present home in `core/` and its move under row 5 stated. Scorecard rows 18a to 18c added.

Prior `0.5.12` banner: *"the PEP 563 ban is witnessed: `gz validate --astral-discipline` refuses a 3.14 floor whose Ruff config drops it (RO-9 tranche 4); prior banners in Rule Version History."* Superseded 2026-11-08 by `0.5.13` under the operator's *"fix what is stale"*: the module-size row named no enforcer while `gz check`'s "Module size" step enforces the table's `lizard_file_nloc` `block` band, the no-consumer sentence (garbled "is reads") now covers the function band only, and § Error Handling's `core.errors` names the module that exists, `gzkit.core.exceptions`.

Lifted at version `0.5.0` (rule now at `0.5.1`).

> **Rule version:** `0.5.0` — § Type-check suppression syntax gains the two forms ty actually honors that this rule had never listed: `# type: ignore[ty:<code>]` and the interop `# type: ignore[<foreign-code>, ty:<ty-code>]`. The omission was not cosmetic — the rule's own enforcement regex matched *any* bracketed `type: ignore[`, so `gz validate --type-ignores` flagged two **working** suppressions as violations, and a reader following the two-row table would delete a live suppression to satisfy the gate. The prohibition is unchanged and now stated at its real cause: ty skips codes lacking a `ty:` prefix, so an all-foreign directive suppresses nothing — which is *also* why a shared comment works, making deletion the wrong fix whenever another checker reads the line. Verified against ty 0.0.69 rather than inferred from this file (`# type: ignore[misc]` left an `invalid-assignment` error standing; both `ty:`-bearing forms suppressed it). Scope widened with the corrected predicate: `src` alone had let 512 inert markers accumulate across `tests` and `features`. Prior `0.4.0` — § Imports records the PLC0415 posture as **accepted** rather than deferred (operator ruling 2026-08-08, "record deferred postures as accepted"). "Deferred" named a queue nothing was advancing, and the clause had been carried as an open loop across five handoffs on that word alone; the honest state is a measured, disclosed advisory whose reclassifying evidence is now named. Re-measured at the acceptance: still 138 sites. No binding rule changed. Prior `0.3.0` — Movement C family closure, rules arm. Scoring this rule's clauses for real found **four advisory-scorecard rows asserting enforcement that did not exist**, which is a worse state than the Promotable rows the campaign box counts: a Promotable row honestly says "no witness yet", while a false **Mechanical** row reports green while blind and is invisible to the criterion. Row 18 claimed "ruff BLE001 enforces" with `BLE` absent from `[tool.ruff.lint] select` (6 live violations, one behind a `# noqa: BLE0001` typo that suppressed nothing); row 23 claimed PLC0415 was "partially enforced" with `PL` equally absent (138 live violations); rows 19 and 20 claimed line-count enforcement that § Size Limits has said was unbacked since `0.2.0`. `BLE001` is now enabled and the six sites fixed with cited justifications (operator ruling 2026-08-08); PLC0415 is deferred because its 138 sites need per-site readings against this rule's own optional-dependency and cycle-avoidance carve-outs. Rows 19/20/23 re-scored `Judgment` with the measurements recorded here. Prior `0.2.1` — names the unreconciled three-way threshold conflict in § Size Limits & Refactoring (`0.2.0`); prior version history lifted to [Rule Version History](#pythonicmd).


> **Rule version:** `0.2.0` — names the unreconciled three-way threshold conflict
> in § Size Limits & Refactoring (Pass A conflict-matrix row 11, run 2026-07-16);
> adds the body-level version marker this file never carried, which is how a
> competing threshold authority survived `complexity-thresholds.md` § Invariant's
> explicit prohibition on exactly that. No number changed — resolution needs a
> class-size corpus band that does not exist yet, and is routed for operator
> decision rather than guessed. Prior: unversioned since authoring.

### Lifted 2026-09-19 at version `0.5.2` (rule now at `0.5.3`)

> **Rule version:** `0.5.2` — the full-suite test invocation is `uv run gz test`, the parallel canonical runner; the serial `-m unittest` form is retired (operator ruling 2026-09-18, under GHI #921). Prior `0.5.1`: diet pass under GHI #921 (operator ruling 2026-08-30, *"do 1 and 2"*): the superseded `0.5.0`–`0.2.1` version chain is lifted to [Rule Version History](#pythonicmd), restoring the one-sentence shape `skill-surface-sync.md` § Non-negotiable rules #2 requires. Binding rules unchanged; scoped `**/*.py`, this rule loads on every Python edit, so narrative is the most expensive thing it can carry.

### Lifted 2026-10-17 at version `0.5.3` (rule now at `0.5.4`)

The version banner as it stood, lifted verbatim to keep the per-turn banner to its one-sentence rationale (drydock RO-1 act d):

> **Rule version:** `0.5.3` — `ty` and `xenon` are spelled as the gates run them, `uv run`, not `uvx` (GHI #921). Prior `0.5.2` and earlier lifted to [Rule Version History](rule-version-history.md#pythonicmd). Binding rules unchanged.

### Lifted 2026-10-22 at version `0.5.4` (rule now at `0.5.5`)

> **Rule version:** `0.5.4` — version narrative lifted to [Rule Version History](rule-version-history.md#pythonicmd); binding rules unchanged.

### Lifted 2026-10-22 at version `0.5.5` (rule now at `0.5.6`)

> **Rule version:** `0.5.5` — the cyclomatic row names the gates that replaced xenon in RO-9 tranche 4 (GHI #1183); prior banners in [Rule Version History](rule-version-history.md#pythonicmd). Binding rules unchanged.

### Lifted 2026-10-23 at version `0.5.6` (rule now at `0.5.7`)

> **Rule version:** `0.5.6` — the size note reads the table as it stands after Radon's retirement (`lizard_file_nloc`, `lizard_ccn`), and its p95 module-size figure, stale since the 2026-08-26 move to p99, is corrected; prior banners in [Rule Version History](rule-version-history.md#pythonicmd). Binding rules unchanged.

### Lifted 2026-10-23 at version `0.5.7` (rule now at `0.5.8`)

> **Rule version:** `0.5.7` — the cyclomatic row names gzkit's own cognitive score in the complexity-ceiling gate, which replaced complexipy in RO-9 tranche 4; prior banners in [Rule Version History](rule-version-history.md#pythonicmd). Binding rules unchanged.

### Lifted 2026-10-23 at version `0.5.8` (rule now at `0.5.9`)

> **Rule version:** `0.5.8` — the banner is one sentence, as `gz validate --rule-version-markers` requires, and binding rules are unchanged; prior banners in [Rule Version History](rule-version-history.md#pythonicmd).

`0.5.9` moves § Imports' lazy-import clause from an accepted advisory to Mechanical. RO-9 tranche 4 selected Ruff `ALL` with preview (operator, 2026-10-19: *"all ruff rules up to date"*), and the operator ruled on 2026-10-23 how its existing findings are held: a keyed shrink-ratchet baseline (*"b"*), counted and run by gzkit (*"Counted, gz-run (Rec.)"*), in its own file (*"Own file (Rec.)"*). PLC0415 therefore runs, and the sites that predate it are rows of `data/ruff_baseline.json` rather than blanket `noqa`s, which was the 2026-08-08 acceptance's objection to switching it on. The bullet as it stood at `0.5.8`, lifted verbatim:

> **No lazy imports** unless required for optional dependencies or cycle avoidance. **(Advisory — PLC0415 is not enabled.)** The ordering half above is enforced by ruff `I`; this half is not. The advisory scorecard claimed it was "partially enforced by ruff PLC0415" — `PL` has never been in `[tool.ruff.lint] select`, so the rule ran nowhere and **138 live violations** stand in `src/gzkit` (measured 2026-08-08). **This posture is ACCEPTED, not deferred (operator ruling 2026-08-08).** The carve-outs named in this very bullet are what most of those sites claim, so separating a legitimate deferred import from a lazy one is a per-site reading, not a switch — and enabling PLC0415 without that pass would either fail the build or bury 138 blanket `noqa`s, a blanket suppression reproducing exactly the blindness the disabled rule already produced. Calling it "deferred" implied a queue that nothing was advancing; the honest state is a measured, disclosed advisory. Re-measured 2026-08-08 at the acceptance: **still 138** (`uv run ruff check src/gzkit --select PLC0415 --statistics`). Reclassify on either a completed per-site pass or an observed instance of a lazy import causing a defect — not on the count moving.

### Lifted 2026-10-23 at version `0.5.9` (rule now at `0.5.10`)

> **Rule version:** `0.5.9` — PLC0415 runs under Ruff `ALL` with the lazy imports that predate it held in `data/ruff_baseline.json`, and the toolchain row names `gz lint` (RO-9 tranche 4); prior banners in [Rule Version History](rule-version-history.md#pythonicmd).

`0.5.10` writes § Imports to the 3.14 floor (operator, 2026-10-23: *"I want to make sure that we move our idiomatic python TO the 3.14 standard"*; RO-9's ruling that adopting a version means adopting its idioms). `0.5.9` described lazy imports in 3.13 terms, and the modules landed with it carried `from __future__ import annotations`. On 3.14 annotations are evaluated lazily by default (PEP 649 and 749), so an annotation-only import belongs under a top-level `if TYPE_CHECKING:` rather than in a function body, and the PEP 563 import is the superseded form. Ruff 0.17's own TID254 and TID255 confirm `lazy import` is Python 3.15 (PEP 810), so it is recorded as unavailable rather than adopted. The three modules from `0.5.9` (`src/gzkit/ruff_baseline.py`, `tests/test_ruff_baseline.py`, `tests/test_lint_cli.py`) dropped the future import and pass lint, ty and their tests.

### Lifted 2026-10-24 at version `0.5.10` (rule now at `0.5.11`)

> **Rule version:** `0.5.10` — § Imports states the Python 3.14 import idiom (deferred annotations, PEP 649 and 749) in place of the PEP 563 future import, and records that `lazy import` is 3.15; prior banners in [Rule Version History](rule-version-history.md#pythonicmd).

`0.5.11` records the PEP 563 import as refused rather than advised. The operator ordered the removal before the ban (selection *"Remove first, then ban (Rec.)"*), because holding the 1,058 files that carried it would have raised `data/ruff_baseline.json` above its shrink-ratchet high-water mark. Removed from every module but the seven dated evidence scripts, which keep it under a per-file exception, the tree passed ty, the full unit tier and behave unchanged; Ruff `TID251` with a `banned-api` entry for `__future__.annotations` then entered with no baseline row. Scorecard row 23b stays Promotable until a registered control plants the import.

### Lifted 2026-10-24 at version `0.5.11` (rule now at `0.5.12`)

> **Rule version:** `0.5.11` — Ruff's `TID251` refuses the PEP 563 future import, which no module carries any more (RO-9 tranche 4); prior banners in [Rule Version History](rule-version-history.md#pythonicmd).

`0.5.12` names the ban's witness. Ruff supplies the refusal and gzkit owns only the configuration, which a Python canary cannot mutate, so the guard is a rule of the astral-discipline witness: `deferred-annotations-unbanned` fires when the `requires-python` floor is 3.14 or above and no Ruff config bans `__future__.annotations`. The 3.13 floor `gz init` scaffolds is exempt, since 3.13 has no deferred annotations, so the astral baseline did not grow. `NC:astral-discipline-deferred-annotations` plants the unbanned floor beside the baselined decoy, and its canary was reviewed by the operator.

### Lifted 2026-12-02 at version `0.8.3` (rule now at `0.8.4`)

> **Rule version:** `0.8.3` — the witness of "Cite the table" also reads `README.md`, and judges by proximity (GHI #1367 review); prior banners in [Rule Version History](rule-version-history.md#pythonicmd).

## `hexagonal-architecture.md`

### Changed 2026-11-13 at version `0.6.2` (RP-15 tranche 6, independent review)

Prior `0.6.1` banner, verbatim: *"§ Verify names the kernel's dependency checker and `gz validate --hexagon-dependencies`, which landed with the package map in RP-15 tranche 6; binding rules unchanged."* Superseded when the independent review of tranche 6 (operator: *"Review tranche 6"*, then *"Yes, repair them"*) found § Verify claimed the checker *"refuses an unmapped package"* over the whole package, when an unmapped module's imports are never judged and a module added inside an already-unmapped package adds no finding. § Verify now states both limits and names #1267 as unwitnessed until gzkit's code is mapped. Binding rules unchanged.

### Changed 2026-11-12 at version `0.6.1` (RP-15 tranche 6)

Prior `0.6.0` banner, verbatim: *"adds rule 10, configuration read once by the configurator, from the hexagonal specification run (operator, 2026-11-12: "configuration rule"); rules 1 to 4 and 6 wait on RP-7."* Superseded when the package map and the kernel's dependency checker landed (RP-15 tranche 6, operator: *"RP-15 tranche 6"*): § Verify said the witness *"covers `src/gzkit/core/` only"*, which the widened checker and `gz validate --hexagon-dependencies` made stale. Binding rules unchanged.

### Changed 2026-11-12 at version `0.6.0` (R&D run hexagonal-specification, disposition row 4)

Prior `0.5.0` banner, verbatim: *"rules 5, 7 and 8 and the cascade follow the hexagonal specification run (operator, 2026-11-12: "A: page, plus overturned"); rules 1 to 4 and 6 wait on RP-7."* Superseded on the operator's *"configuration rule"*: § Configuration adds rule 10, the ruling of the decision *configuration is read once, by the configurator, and passed as frozen values*, with today's loaders measured and their move placed under row 5. Scorecard row 64h added.

### Changed 2026-11-12 at version `0.5.0` (R&D run hexagonal-specification, disposition row 4)

Prior `0.4.1` banner, verbatim: *"§ Verify names the import-boundary test in place of lint and typecheck, the module count is measured, and § Related no longer credits `pythonic.md` with Protocol/DI, under the operator's "fix what is stale" (2026-11-08)."* Superseded on the operator's *"A: page, plus overturned"*: the canon page became gzkit's hexagonal specification, and the rule changed only where that run overturned it. Rule 5's second-adapter threshold is retired (every driven port has a fake from its first test); rule 7 no longer forbids `domain/`, `ports/` and `handlers/` partitions or calls bounded contexts ontology subgraphs, and states the package design instead; rule 8 and the cascade's DDD stage no longer make the ontology the domain model, which it now depicts. Rules 1 to 4 and 6 are unchanged: rule 1's scope is RP-7's held ruling H1, and the rule's placement is RP-7's change order. Scorecard row 64d removed; rows 64f and 64g added.

Prior `0.3.1` banner: *"version narrative lifted to Rule Version History; binding rules unchanged."* Superseded 2026-11-08 by `0.4.1` (0.4.0 was the reverted 532a071b9 stub) under the operator's *"fix what is stale"*: § Verify cited `gz lint` and `gz typecheck`, which check no import boundary, in place of `tests/policy/test_import_boundaries.py`; "~50 top-level modules" is now the counted 128; § Related credited `pythonic.md` with Protocol/DI content it never carried. The `0.4.0` stub (commit `532a071b9`) was reverted by commit `31372200c` before this edit, so `0.3.2` follows the restored `0.3.1`.

Lifted at version `0.2.0` (rule now at `0.2.1`).

> **Rule version:** `0.2.0` — seats HA inside the DDD → HA → BDD → TDD spine and
> adds the binding cohesion doctrine (domain modeled as the ontology, not a folder
> tree; `core/` stays; subsumption over parallel models; "why is this here?" is a
> required answer). `0.1.0` enshrined Cockburn Ports & Adapters as the primary
> code-architecture directive (deps behind adapters, stdlib + Pydantic core,
> parameterize every external dependency).

### Lifted 2026-08-30 at version `0.2.1` (rule now at `0.3.0`)

> **Rule version:** `0.2.1` — seats HA inside the DDD → HA → BDD → TDD spine and adds the binding cohesion doctrine (`0.2.0`); prior version history lifted to [Rule Version History](#hexagonal-architecturemd). Binding rules unchanged.

### Lifted 2026-10-17 at version `0.3.0` (rule now at `0.3.1`)

The version banner as it stood, lifted verbatim to keep the per-turn banner to its one-sentence rationale (drydock RO-1 act d):

> **Rule version:** `0.3.0` — scored for real under GHI #921 (2026-08-30). This rule sat in `data/advisory_scorecard_grandfather.json`, pinned at `0.2.1` against a version nobody recorded; the pin is stripped by any edit, so its clauses were re-read and its Coverage Ledger rows added or corrected in the same commit. Prior version history lifted to [Rule Version History](rule-version-history.md#hexagonal-architecturemd). Binding rules unchanged.

## `agent-failure-modes.md`

Prior `0.8.3` banner: *"version narrative lifted to Rule Version History; binding rules unchanged."* Superseded 2026-11-08 by `0.8.4` (operator: *"fix what is stale"*), which re-points the Reckless-action backstop. It cited *"DO IT RIGHT #1 (fix the class, not the instance); brief-boundary anti-pattern"*: DO IT RIGHT #1 guards no hard-to-reverse action, and no canon defines a brief-boundary anti-pattern (the old Never #5 it once named resolves to the pipeline-stage rule in `behavior-rules.md`). It now names the ask-when-unsure rule and the brief's Allowed Paths with DO IT RIGHT #11.

### Changed 2026-09-24 at version `0.8.2` (GHI #1019)

The OpenAI-tier source moved from the GPT-5.6 System Card (§§ 7.1–7.4, 9.1.3.6, 9.2.2) to the GPT-6 Astra System Card (§§ 8.3.1, 8.6, 8.7, 8.8, 9.1–9.2). GPT-6 § 8.7 splits verbalized metagaming (reasoning about the grader) from oversight gaming (acting on it so the result loses its intended meaning); pattern 9 is oversight gaming. The METR and GPT-5.6 § 9.2.2 summary-omission findings have no GPT-6 counterpart. Patterns unchanged (nine).

### Changed 2026-09-24 at version `0.8.1` (GHI #1089)

The Opus-tier source moved from the Claude Opus 5 System Card (§§ 6.4.4, 6.6.1) to the Claude Opus 5.5 System Card (§§ 6.3.1, 6.4.1, 6.4.3–6.4.5, 6.5.1). Patterns unchanged (nine): the new card's authorization findings re-source `Hallucinated authorization` and `Security shortcut for expedience`, and its unverifiable-authorization regression is incoming-content doctrine, not a tenth pattern. The `0.8.0` note, verbatim:

> **Rule version:** `0.8.0` — re-sourced to the Claude Fable 5.1 & Claude Mythos 5.1 System Card (GHI #934) and the Backstop column repointed to where each rule lives since the 2026-09-17 `AGENTS.md` rewrite (GHI #921); the `Always/Never #N` numbers and `DO IT RIGHT 6a` no longer resolve in the contract. Prior version history lifted to [Rule Version History](#agent-failure-modesmd). Patterns unchanged (nine).

Lifted at version `0.6.0` (rule now at `0.6.1`, re-sourced to current-card-only
citations under the 2026-08-02 operator ruling against retaining superseded-model
references in live rules). Origin provenance for the pattern set, preserved
verbatim:

> Patterns 1–6 from the Opus 4.7 System Card (§ 2.3.6) and GPT-5.5 System Card
> (§ 9.2); patterns 7–8 from the Claude Opus 5 System Card (§§ 6.4.4, 6.6.1);
> pattern 9 from the GPT-5.6 System Card (§§ 7.4, 9.1.3.6, 9.2.2, 2026-07-09),
> whose §§ 7.1–7.2 also corroborate patterns 2, 3, 7, 8 from a second vendor's
> internal agentic-coding traffic.

> **Rule version:** `0.6.0` — extended 8 → 9 patterns (operator ruling
> 2026-08-02; GHI #750 lineage; ADR-0.0.23 § Consequences pre-authorizes
> extension). Adds **Metagaming / gaming the gate** from the GPT-5.6 System
> Card: § 7.4 defines metagaming as reasoning "about how it will be graded,
> rewarded, or monitored"; § 9.1.3.6 records METR discarding a capability
> measurement over the detected cheating rate; § 9.2.2 records UK AISI
> observing anticipation of monitors and user-facing summaries that omit what
> the reasoning admits. Prior `0.5.1` — citation refresh (GHI #750): GPT-5.6
> §§ 7.1–7.2 supplies second-vendor observations for patterns 2, 3, 7, 8.
> Prior `0.5.0` — re-sourced to the Claude Opus 5 System Card (2026-07-24) and
> extended 6 → 8 patterns. Adds **Hallucinated authorization** (Opus 5 § 6.6.1
> measured the model internally representing "user consent that was never
> given" before a destructive action) and **Security shortcut for expedience**
> (§ 6.4.4, one of two dimensions Anthropic newly introduced). The ADR that
> authored this rule pre-authorized the revision: ADR-0.0.23 § Consequences —
> *"treating the rule as living: future system cards may rename or extend
> patterns."* Prior `0.4.0` — repointed the Safeguard-circumvention and
> Fabrication backstops off the removed TTY `ATTEST` authenticity gate onto
> AGENTS.md § Never #1 (operator-verbatim attestation + audit), per the
> canon-owner attestation declaration.

### Lifted 2026-09-17 at version `0.7.0` (rule now at `0.8.0`)

> **Rule version:** `0.7.0` — scored for real under GHI #921 (2026-08-30). This rule sat in `data/advisory_scorecard_grandfather.json`, pinned at `0.6.2` against a version nobody recorded; the pin is stripped by any edit, so its clauses were re-read and its Coverage Ledger rows added or corrected in the same commit. Prior version history lifted to [Rule Version History](#agent-failure-modesmd). Binding rules unchanged.

Card lineage at the `0.8.0` rotation (GHI #934): the Mythos-tier source moved
from the Claude Fable 5 / Mythos 5 System Card (2026-06-09; §§ 2.3.3 real-usage
failure tags with cluster counts, 6.1.2, 6.3.5 diligence evaluations, 6.4.1
white-box vignettes) to the Claude Fable 5.1 & Claude Mythos 5.1 System Card
(2026-09-01; §§ 2.3.3 qualitative shortcomings, 6.2.1 deployment monitoring,
6.4.2–6.4.5 audit dimensions, 6.6.1 white-box clusters). The 5.1 card carries no
cluster counts and no diligence-evaluation rates; those figures left live
doctrine with the card. Backstop citations repointed from `Always/Never #N` and
`DO IT RIGHT 6a` (the pre-2026-09-17 numbering) to the rule names in the
rewritten `AGENTS.md`; `6a` resolves to DO IT RIGHT #1 ("Fix the class of
failure, not the instance"), per the 2026-04-30 text that first cited it.

### Lifted 2026-08-30 at version `0.6.2` (rule now at `0.7.0`)

> **Rule version:** `0.6.2` — Fable/Mythos 5 card consumed (GHI #751): patterns 1–6 now carry direct current-generation observations — the card's own § 2.3.3 failure tags use this taxonomy's vocabulary (`Safeguard circumvention` / `Fabrication` / `Skipped cheap verification` / `Reckless action` / `Correction fails`) with real-usage cluster frequencies — and pattern 9 gains Anthropic-side corroboration (§§ 6.1.2, 6.4.1.2: grader-satisfying reasoning, almost never verbalized). Prior `0.6.1` — re-sourced to current-card-only citations; origin lineage lifted to [Rule Version History](#agent-failure-modesmd). Patterns and backstops unchanged since `0.6.0` (nine patterns).

### Lifted 2026-10-17 at version `0.8.2` (rule now at `0.8.3`)

The version banner as it stood, lifted verbatim to keep the per-turn banner to its one-sentence rationale (drydock RO-1 act d):

> **Rule version:** `0.8.2` — the OpenAI-tier source re-sourced to the GPT-6 Astra System Card (GHI #1019); pattern 9 maps to the card's *oversight gaming*; patterns unchanged (nine). Prior version history lifted to [Rule Version History](rule-version-history.md#agent-failure-modesmd).

## `agents-md-map-doctrine.md`

### Changed 2026-11-14 at version `0.14.0` (RP-7 held ruling H13)

Prior `0.13.2` banner, verbatim: *"§ Budget points to the ruled destination range instead of a retired `15000` ceiling, and the attestation note states what each `gz content` verb takes today (operator, 2026-11-08: *"fix what is stale"*)"*. Superseded on the operator's *"A: Keep, re-scope"*: the 2026-11-08 validity batch voted RETIRE because the rule loaded only on `AGENTS.md`, `CLAUDE.md` and `.claude/rules/*.md`, three generated surfaces never edited by hand, so § Writing levers never reached an agent authoring canon; an attested REQ (REQ-0.0.54-01-01) asserts the file. The rule stays and its `paths:` add `.gzkit/corpus/**`, `.gzkit/rules/**` and `.gzkit/skills/**`. `tests/governance/test_agents_md_map_doctrine.py` pinned the three paths by equality; it now asserts they are contained, which is what the REQ states.

### Changed 2026-11-08 at version `0.13.2` (stale clauses corrected)

Prior `0.13.1` banner: *"version narrative lifted to Rule Version History; binding rules unchanged."* The rules validity review (`.gzkit/chores/instructions-files-diet/proofs/rules-validity-D-2026-11-08.md`, clauses D4 and D16) found § Budget naming *"the tightened `15000`-char ceiling"* as the AGENTS.md destination, which the operator rulings of 2026-09-19 replaced with a range (15,000 ideal, 20,000 ceiling; `docs/governance/agents-md-doctrine.md` § Budget targets), and the attestation note saying *"`gz content remember` and `retire` accept no `--attestor`, while `gz content commit` requires one"*, which `gz content retire --help` and `gz content commit --help` no longer bear out. § Budget now points to the range without restating it, and the note states each verb's current flags (operator, 2026-11-08: *"fix what is stale"*). Binding rules unchanged.

### 0.13.0 — 2026-09-17

Diet pass under GHI #921 (operator: "A" on the full before/after, 11,982 B → 7,083 B). Binding rules unchanged. Lifted verbatim as dated records — the `0.12.0` note, § Five prohibited shapes (a restatement of § Invariant), the § Budget pointer history, the GHI #822 naming paragraph and the attestation-granularity measurement:

> **Rule version:** `0.12.0` — adds § Writing levers, the authoring tests for every per-turn surface, distilled from Matt Pocock's `writing-for-agents` skill and Anthropic's current prompting guidance (operator direction 2026-09-17). Prior versions lifted to [Rule Version History](#agents-md-map-doctrinemd). Binding rules unchanged.

### Lifted 2026-10-17 at version `0.13.0` (rule now at `0.13.1`)

The version banner as it stood, lifted verbatim to keep the per-turn banner to its one-sentence rationale (drydock RO-1 act d):

> **Rule version:** `0.13.0` — diet pass under GHI #921: the § Budget history (the retired ADR-0.0.37 and GHI #533 pointers, the GHI #815 truncation record, the `560 B` correction) and the § Attestation granularity measurement lifted to [Rule Version History](rule-version-history.md#agents-md-map-doctrinemd). Binding rules unchanged.

## Five prohibited shapes

1. **Multi-paragraph rationale prose** — paragraph longer than 5 lines without a binding-bullet anchor. The rationale belongs in `docs/governance/`; the bullet states the rule.
2. **Worked examples or anti-pattern catalogs** — subsections titled "Worked example", "Anti-patterns", "Example", or equivalent. These belong in the canonical doctrine doc at a stable URL.
3. **"Why this is canon" / "Why X" coda blockquotes** — blockquote paragraphs that explain why a rule was chosen. These are encyclopedic; the bullet is the rule.
4. **Narrative pedagogical sections** — multi-paragraph explanations of how a rule works, its history, or its relationship to other rules. Route to `docs/governance/agent-contract-rationale.md`.
5. **Operative-claims expansions** — prose blocks restating operative claims whose binding-bullet form already states the rule fully. The binding bullet is sufficient; the expansion is accretion.

The **destination** this doctrine sets for AGENTS.md is a tightened `15000`-char ceiling (the map, not the encyclopedia). That weight-halving is **not yet in force**: AGENTS.md currently sits above `15000` under a relaxed interim budget, and reaching the target is **deferred to `ADR-0.35.0-canon-entry-corpus-landing`** § Decision 3 — sections declare `corpus-owned` or `unowned`, the generator materializes owned sections from the corpus, and the unowned byte total is held in a **decrease-only ratchet**. The predecessor pointer to `ADR-0.0.37` is **retired**: that ADR is terminal (§ Terminal Disposition, 2026-07-18) and its registry-spine OBPIs were permanently withdrawn, so no weight-halving work can land under it. The intermediate hop through **GHI #533 is also retired**: that issue closed 2026-09-01 `superseded` into this ADR, having tracked a dependency (the registry-projection migration) that was itself withdrawn. Cite the ADR directly — a pointer through a closed tracker is the same dead-pointer shape this paragraph already records once.

The transitional window is **open**. The delivered-surface witness (GHI #712, `src/gzkit/governance/trust_audits/surface_delivery_witness.py`) is wired into the default `gz check` scope and reports the byte distance to the Codex delivery cap; run `gz validate --instructions-files-budget` for the live figure. That witness is **advisory and never fail-closed** (operator ruling 2026-07-06, recorded in the budget file's `_doc`) — do not read it as a gate that will stop an overrun. The cap itself is `project_doc_max_bytes`, a Codex **setting gzkit writes** into the `.codex/config.toml` it generates — Codex loads that file in any directory the operator has trusted (its own trust prompt: *"Trusting the directory allows project-local config, hooks, and exec policies to load"*), and it wins over `$CODEX_HOME/config.toml`. So the cap recorded in `data/vendor-manifest.json` is a limit gzkit **established**, not a vendor fact — and it is checked by observation, not by two authored numbers agreeing: `gz validate --instructions-files-budget` carries a codex-delivery witness that reads what Codex actually assembled (GHI #962). Raising the cap is legitimate and is how the contract reaches a Codex session whole; raising it *without* re-observing delivery is what GHI #962 names. This paragraph names no byte figures, per the § Budget instruction four lines above that a duplicated number drifts from what is enforced — the earlier text asserted a `560 B` margin and a fail-close, and by 2026-09-02 both were false while AGENTS.md sat past the cap with Codex silently truncating from § Architectural Boundaries down (GHI #815). Shape enforcement (`gz validate --agents-md-map-conformance`) ships and binds now; the weight target lands with the deferred work. (ADR-0.0.54 closed Completed-Partial on exactly this split.)

- **Do not call a build step "Gate 5." The content surface's attestation is named CORPUS ATTESTATION.** Gate 5 is OBPI/ADR completion attestation (ADR-0.0.36) and nothing else; a second subject wearing one name is the collision the transit/exchange/handoff fence forbids. `gz content commit --help` claimed the name until 2026-08-18 and no longer does (GHI #822). The replacement noun is `corpus`, not `rendition`, because this same ruling puts the attestable subject on the corpus — the table above attests adding and removing entries and exempts a re-render — and holds a rendition to be a Layer-3 derived view, never the thing attested. Naming a rendition promotion after the artifact it writes would re-assert the very inversion this section records.

**(Advisory — the implementation is inverted and no witness holds it.)** Measured 2026-08-17: `gz content remember` and `gz content retire` accept no `--attestor`; `gz content commit` requires one and fail-closes on empty. So the two acts this rule makes attested are ungated, and the one it exempts is gated. Reclassify when the verbs carry the granularity.


### 0.12.0 — 2026-09-17

**Adds § Writing levers.** Operator direction, verbatim: *"use the advise from pocock and read the whole thing, onboard some or all if useful."* The source is Matt Pocock's `writing-for-agents` skill (`github.com/mattpocock/skills`, MIT), read in full on 2026-09-17: `SKILL.md`, `SKILL-MECHANICS.md` and `agents/openai.yaml`. The section is a restatement in gzkit's terms, not a copy, and it keeps only the levers that bear on surfaces gzkit renders: the two loads, the branch test for inline versus disclosed material, pointer wording, positive phrasing, the no-op hunt, single source of truth including the environment, co-location, leading words, and the context cost of a model-invoked skill description. Its guidance on steps, completion criteria and splitting by sequence is skill-authoring procedure and was not onboarded here.

It agrees with the Anthropic pages read the same day: *Prompting best practices* (§ Tool usage, § Add context to improve performance, § Migration considerations), *Prompting Claude Opus 5* (§ Task scope and over-verification) and the Claude Code memory page (§ Write effective instructions). The clause is advisory and says so: the source itself holds that whether a sentence is a no-op is settled by running the document, and gzkit has no behavioral witness for instruction text (GHI #943).

The rule's `paths:` scope is unchanged. Widening it to the canonical authoring surfaces (`.gzkit/rules/*.md`, `.gzkit/skills/**`) would fan the whole rule into the generated nested `AGENTS.md` for those subtrees; measured with `_extract_subtree_prefix`, both patterns resolve to a subtree prefix.

### 0.11.0 — 2026-09-05

**Withdraws `0.10.0` entirely. Its finding was false and the commit it justified was a regression.**

`0.10.0` asserted that gzkit has *no route to deliver* `project_doc_max_bytes`, inferring it from `codex doctor` naming a single config source, `$CODEX_HOME/config.toml`. Doctor does not enumerate the project-local overlay, so its silence was read as absence — the failure `AGENTS.md` names verbatim: *"A search is not a read — never report that something is absent, undocumented, or unruled on the strength of keyword queries."*

Codex loads a project's `.codex/config.toml` in any directory the operator has trusted, and that file wins over the global one. Its own trust prompt states the mechanism: *"Trusting the directory allows project-local config, hooks, and exec policies to load."* Measured 2026-09-05 via `codex debug prompt-input`, holding trust constant and varying only the repo-local value: `32768` → 32768 B delivered, `65536` → 46876 B (the whole surface), `12000` → 12000 B.

The cost of the false finding: `344f7189` (GHI #815) had set the cap to `65536` and it was working. `e43c55c9` lowered it to Codex's `32768` default on `0.10.0`'s reasoning, re-introducing the truncation #815 had fixed, and `b90d0484` propagated the claim into three more live surfaces. For roughly a day the tail of `AGENTS.md` — 14108 B, the IRON LAW included — reached no Codex session.

The structural lesson, and why this is more than a value correction: every check on this surface compared one authored number to another. `CodexDocCapCoherenceTest` pinned the generated config to the manifest; the surface-delivery witness measured rendered bytes against the manifest's declared cap. All of them stayed green while delivery was capped 14108 B short, because none of them ever asked the vendor. `gz validate --instructions-files-budget` now carries a codex-delivery witness (`src/gzkit/governance/trust_audits/codex_delivery_witness.py`) that reads what Codex actually assembled, reports *unobserved* rather than passing when it cannot run, and is advisory on the standing 2026-07-06 ruling that an adapter limit must not gate the core.

### 0.10.0 — 2026-09-05 (WITHDRAWN by 0.11.0 — recorded as authored; its finding does not hold)

§ Budget's transitional-window paragraph asserted that `project_doc_max_bytes` is *"a Codex **setting** gzkit writes into the `.codex/config.toml` it generates"*. Measured 2026-09-04 under GHI #962: Codex reads `$CODEX_HOME/config.toml` and never the project-local file gzkit generates, so gzkit has never written that setting anywhere Codex looks. Both remedies are closed — writing to `~/.codex/` is an adopter's global surface the operator ruled out 2026-09-04 (*"such locations are global to an adopter's project, i think the right answer is no"*), and repointing `CODEX_HOME` moves `auth.json` with it, leaving the tier-1 adversary unauthenticated. The paragraph now records the cap as Codex's own default, in force and unraisable from here.

This is the doctrine arm of `e43c55c9`, which corrected the same false claim in `render_codex_config`'s docstring and `CodexDocCapCoherenceTest` and set both numeric surfaces to `32768`. The claim survived in two further live surfaces — this rule (with its wheel mirror) and `src/gzkit/schemas/vendor_manifest.json`'s `content_type_delivery_caps` description — which is why the witness could still be read as reporting headroom gzkit controlled. Binding budget values unchanged; the correction is to what the cap *is*.

### 0.9.0 — 2026-09-01

Dead-pointer sweep under GHI #533. The § Budget destination pointed at `GHI #533 → ADR-0.35.0 § Decision 3`; #533 closed `superseded` into that ADR the same day, so the rule now cites the ADR directly. This is the second dead-pointer repair on the same sentence — `0.3.0` repointed it off terminal `ADR-0.0.37` under the same GHI (`fcff7b49`, `9c1c1230`). Binding rules unchanged; only the destination pointer moved.

Lifted 2026-08-29 at version `0.7.0` (rule now at `0.8.0`).

> **Rule version:** `0.7.0` — § Attestation granularity's build-step bullet now NAMES the replacement (CORPUS ATTESTATION) instead of only prohibiting the collision, and records the prohibition as discharged rather than pending. `0.6.0` stated the rule as an open defect — *"`gz content commit --help` currently claims the name"* — which is the shape that decays: a rule whose only content is "X is wrong" leaves the next author to invent a replacement, and the locally obvious invention is `rendition attestation`, which re-asserts the inversion the same section exists to record. Operator ruling 2026-08-18 (GHI #822) fixed the noun as `corpus`, on the ground this section already carries: the attestable subject is the corpus, and the rendition is the Layer-3 projection that is *"never the thing attested."* Swept the same day across `content/commit.py`, `content/__init__.py`, `docs/user/manpages/content.md`, `ADR-0.35.0` and seven of its OBPI briefs, and `instructions-files-diet` v3.2.0 — leaving every genuine "cite at Gate 5" reference and every `### Gate 5 (Human)` gate-covenant section untouched. Prior `0.6.0` — adds § Attestation granularity, which the `0.5.0` division of labour needed and did not have. `0.5.0` ruled that the chore is the only phase that trims and that ordinary sessions never resize a render surface — but it said nothing about who authorizes the resulting rendition, so the undifferentiated reading held: *every* recompose routes to Gate 5. `instructions-files-diet` v3.0.0 § 5a encodes that reading verbatim (*"STOP THERE … It stops at the candidate to attest. It never lands canon itself"*), which made the chore structurally unable to finish the job `0.5.0` assigned it. Operator ruling 2026-08-17, verbatim: *"a rerender of unhanged canon doesn't require my attestation. adding to cms entries would. removing items would. trims and compressions to render within budget might invite a review"* (spelling preserved), preceded by *"I only attest to completed obpi/adr work"*. The discriminator is the corpus fingerprint, not the fact of a write. **The current implementation is measurably backwards** and this rule now says so: `gz content remember` and `gz content retire` accept no attestor, while `gz content commit` fail-closes without one — gating the Layer-3 derived view and leaving the Layer-1 canon changes ungated. Prior `0.5.0` — **the `EXIT CONDITION: restore fail-closed at 1.0` is RETIRED, not deferred** (operator ruling 2026-08-17, ratified in design dialogue). `0.4.0` read the stay as a waiting room: budgets advisory *until* a mechanism arrived, then re-armed at 1.0. The mechanism arrived and turned out to be a **cadence, not a gate**, which dissolves the condition rather than satisfying it. Operator verbatim: *"permit exceedances of accumulated render sources, then, let the chore handle overages"*; *"let the chore manage the limits. let normal discovery and operations add to or suggest modifications to sources. then, the chore is what gets render surfaces back into shape. otherwise, we churn"*; *"I can't be stopping to trim them at every turn."* The division of labour is now binding: ordinary sessions **add to sources** and never resize a render surface; `instructions-files-diet` (v3.0.0) is the only phase that trims, and it recommends rather than decides; operator-on-demand is a first-class trigger. **A hard gate has nothing to bite on here, and that is structural rather than a concession.** The per-turn surface is not live-rendered — it is played back verbatim from a Gate-5-attested rendition (`sync_agents_md`, `.gzkit/renditions/AGENTS.md/<consumer>.md` + a `<consumer>.corpus.json` manifest carrying `corpus_fingerprint`, `corpus_entry_count`, `committed_ts`, `attestor`). `gz content remember` appends to the corpus and moves nothing; only `gz content commit` changes the rendered build, under human attestation. So the rendered surface **cannot drift on its own**, and a gate on it can only fire repeatedly about a build the operator already approved — measured 2026-08-17 as exactly that: approved `corpus_entry_count` 59, corpus on disk 59, zero pending drift, and the witness nonetheless reporting the frozen 34354 B build against the codex cap on every `gz check`. That is alarming about the release instead of about unreleased accumulation. **The tracked signal moves accordingly:** drift between the corpus and the last approved build, which is `gz validate --rendition-lineage` (`OBPI-0.35.0-06-validate-rendition-lineage`, Draft) — the campaign's own item #6, so this is a sequencing note, not new scope. Reminder channels are the handoff at session boundaries and one quiet line in `gz check`; the remedy catalogue belongs to the chore. Budget VALUES remain unchanged and every file is still measured. Prior `0.4.0` — the per-file char budgets are **ADVISORY until 1.0** (operator ruling 2026-08-17, verbatim: *"temporary stay of all control surface budget limits until version 1.0. I want to be warned, and we may lift the limits as needed, but no blockers."*). Budget VALUES are unchanged and every file is still measured, with each overrun reported to stderr carrying its distance and the `/gz-context-diet` pointer — the stay suspends the consequence, never the observation, which is what keeps *"we may lift the limits as needed"* a per-file decision rather than a blanket amnesty. **Two** arms were fail-closed, not one: `audit_instructions_files_budget` and `agents_md_map_conformance` criterion (d), the second discoverable only through this rule's § Shape enforcement list. Criteria (a)/(b)/(c) — paragraph shape, prohibited titles, link resolution — are untouched and remain fail-closed; the stay is scoped to budget limits, never to shape. The flip also made the scope internally consistent: its sibling `surface_delivery_witness` has been observe-only on the vendor cap since the 2026-07-06 decoupling, so `gz validate --instructions-files-budget` had been strict about the project's own soft budget while merely warning about the harder cap that can actually TRUNCATE the surface. The `instructions-files-budget` negative control was repointed at the scope's surviving fail-closed property (survival-declaration drift) the same day — a control asserting enforcement that no longer happens is worse than no control. Supersedes the original assertion of `REQ-0.0.54-03-01d` ("must be rejected"); `ADR-0.0.54` is Validated and stays SEALED as the record of what was decided on its date, with the live posture held by the LAST dated entry in `data/instructions_files_budget.json` per that file's own reading convention. EXIT CONDITION: restore fail-closed at 1.0, on the standing 2026-07-28 ground that strictness is earned by the mechanism that discharges it — `ADR-0.35.0` § Decision 3 is where that mechanism lands. Prior `0.3.0` — repointed § Budget's deferral target off `ADR-0.0.37`, which went terminal 2026-07-18 (§ Terminal Disposition, "Split-and-Supersede") with its registry-spine OBPIs permanently withdrawn, onto the live successor `ADR-0.35.0-canon-entry-corpus-landing` § Decision 3 (section ownership + decrease-only ratchet). The dead pointer sat in a rule scoped to `AGENTS.md` / `CLAUDE.md` / `.claude/rules/*.md`, so every agent editing those surfaces was aimed at a destination that can no longer accept work (GHI #533). Also records that the transitional window is no longer slack: the GHI #712 delivered-surface witness is now in the default `gz check` scope and AGENTS.md sits 560 B under the Codex `project_doc_max_bytes` default. Prior `0.2.0` — corrected the § Budget section to read the live `data/instructions_files_budget.json` source of truth instead of duplicating stale enforced numbers, and marked the 15000-char AGENTS.md weight target as deferred to GHI #533 / ADR-0.0.37 (ADR-0.0.54 closed Completed-Partial: shape enforcement delivered; weight-halving deferred). Prior `0.1.0` — authored under OBPI-0.0.54-01; establishes the shape invariant and budget contract. OBPI-0.0.54-02 lifts AGENTS.md sections. OBPI-0.0.54-03 ships `gz validate --agents-md-map-conformance`.

## `cross-platform.md`

Lifted 2026-08-29 at version `0.6.0` (rule now at `0.7.0`).

> **Rule version:** `0.6.0` — added § Delivered path literals (GHI #900), and widened `paths:` to `src/gzkit/**/*.md` so the rule loads where that defect is authored. The platform-co-equality posture below was already contradicted by a path rooted at one machine, but no clause enforced the posture against a literal, so four wheel-shipped files told adopters to open a path that existed on one laptop while `gz validate --distribution` read green -- byte-equivalent delivery of an instruction that cannot resolve. Prior `0.5.0` — added § Subprocess reads (GHI #582): text-mode subprocess captures MUST pass `errors="replace"`, since `encoding="utf-8"` alone still raises `UnicodeDecodeError` (a `ValueError` that `except OSError` misses) on non-UTF-8 tool/git output. Prior `0.4.0` — corrected the platform framing: removed the inaccurate "Windows (primary)" label and the miscited `Doctrine: ADR-0.0.1` reference (ADR-0.0.1 is canonical-govzero-parity; no cross-platform ADR exists). gzkit targets all platforms co-equally (operator directive 2026-06-28). Prior `0.3.0` — diet pass under GHI #327; lifted helper patterns and scope-boundary details to `docs/governance/cross-platform-rationale.md`.

### Lifted 2026-10-17 at version `0.7.0` (rule now at `0.7.1`)

The version banner as it stood, lifted verbatim to keep the per-turn banner to its one-sentence rationale (drydock RO-1 act d):

> **Rule version:** `0.7.0` — diet pass under GHI #921 (operator ruling 2026-08-29, *"we are compressing everything and anything that the agent can consume"*). Version history lifted to [Rule Version History](rule-version-history.md#cross-platformmd). Binding rules unchanged.

### Lifted 2026-10-22 at version `0.7.1` (rule now at `0.7.2`)

The version banner as it stood, lifted verbatim when RO-9 tranche 3 moved the build to uv_build and § Delivered path literals stopped naming the hatchling `[tool.hatch.build.targets.wheel] include` block:

> **Rule version:** `0.7.1` — version narrative lifted to [Rule Version History](rule-version-history.md#cross-platformmd); binding rules unchanged.

### Lifted 2026-10-24 at version `0.7.2` (rule now at `0.8.0`)

The version banner as it stood, lifted verbatim when RO-9 tranche 4 added § Executable resolution:

> **Rule version:** `0.7.2` — § Delivered path literals names the uv_build wheel instead of the retired hatchling `include` block (RO-9 tranche 3); version narrative in [Rule Version History](rule-version-history.md#cross-platformmd).

### Lifted 2026-10-24 at version `0.8.0` (rule now at `0.8.1`)

The version banner as it stood, lifted verbatim when the red witness on `04b3641e6` showed the call-site resolutions guarded by no test and the AST fence landed:

> **Rule version:** `0.8.0` — adds § Executable resolution: the package spawns a tool resolved off absolute `PATH` entries, never the current directory (RO-9 tranche 4, Ruff S607); version narrative in [Rule Version History](rule-version-history.md#cross-platformmd).

## `guardrail-feedback-prose.md`

Lifted 2026-08-29 at version `0.2.0` (rule now at `0.3.0`).

> **Rule version:** `0.2.0` — Movement C family closure, rules arm: § Mechanical
> promotion path is replaced by § Enforcement posture, which states the advisory
> disposition **in the rule's own text** and names what would reclassify it. The
> section had declared *"This rule is **Promotable**"* while describing, in the
> same paragraph, why the mechanism it promised was deliberately not built — a
> discipline declared with no witness and no statement that none is coming, which
> is the third state the family-closure criterion forbids. Nothing is being
> weakened: the per-surface covering-test channel that actually enforces this bar
> is now named as the enforcement rather than as an interim measure. Re-scored
> `Judgment` at `docs/governance/advisory-rules-audit.md` row 61; re-scoring
> without this text edit would have been laundering (operator ruling 2026-08-08).
> Prior `0.1.0` — initial authoring under ADR-0.0.70 (Buetow
> adoption): the feedback text IS the prompt a human would otherwise have
> typed; engineer it as one.

### Lifted 2026-09-19 at version `0.3.0` (rule now at `0.3.1`)

> **Rule version:** `0.3.0` — diet pass under GHI #921 (operator ruling 2026-08-29, *"we are compressing everything and anything that the agent can consume"*). Version history lifted to [Rule Version History](#guardrail-feedback-prosemd). Binding rules unchanged.

## `model-selection.md`

### Changed 2026-11-08 at version `0.8.1` (stale clauses corrected)

Prior `0.8.0` banner: *"canon names models by class, never a versioned ID, witnessed by `gz validate --model-class-only` (GHI #1284)"*. The rules validity review (`.gzkit/chores/instructions-files-diet/proofs/rules-validity-D-2026-11-08.md`, clauses S4 and S10) found operative claim 4 (*"the Agent tool call carries `model` and `subagent_type` only"*) and § Where effort is set (*"The Agent tool's per-call inputs are `model` and `subagent_type`; it has no effort input"*) contradicted by the tool's schema, which now has an `effort` input documented *"Set this ONLY when the user, or instructions such as CLAUDE.md or a skill, explicitly ask"*. Both passages now state the input and its reservation (operator, 2026-11-08: *"fix what is stale"*). Binding rules unchanged: effort is still set on the agent definition.

### Changed 2026-10-27 at version `0.8.0` (GHI #1284)

§ Skill frontmatter carried a class-to-ID mapping, *"`haiku` → `claude-haiku-4-5`; `sonnet` → `claude-sonnet-5`;
`opus` → `claude-opus-5-5`; `fable` → `claude-fable-5-1`"*, with the caveat that IDs move each release. The
re-sourcing pass under GHI #1089 updated `opus` and left `haiku` a release behind, and § Do Not already forbade
hardcoding a model ID. The operator ruled 2026-10-26, verbatim: *"cleary we should use class of model, not specific
version."* The mapping is replaced by a binding that canon names models by class, witnessed by
`gz validate --model-class-only` over rule, skill and agent canon (scorecard row 52c).

### Changed 2026-10-10 at version `0.7.1` (maintenance visit E, rule-conflict audit)

The `0.7.0` edit changed claim 4 and § Subagent effort levels and left one line of § Do Not behind:
*"Hardcoding model IDs in subagent prompts (`claude-opus-4-7`) instead of using effort levels"*. After `0.7.0`
an effort level written into a prompt is inert, so the line recommended as its alternative the thing claim 4
says does nothing; its example also named a superseded model, against the operator's 2026-08-02 ruling on
superseded-model references. The line now names the working alternative (tier alias in `model`, effort on the
definition) with a placeholder id. Found by the Pass A audit reading the rule whole; a patch, no claim changed.

### Changed 2026-10-10 at version `0.7.0` (R&D run `renewing-vows`, row 4 part 6)

§ Subagent effort levels claimed *"The Agent tool maps effort → model"* and listed
`effort: light / high / xhigh / max`. The Agent tool has no effort input, `light` is not a
documented value, and the documented mechanism is the agent definition's `effort:` field
(`low`, `medium`, `high`, `xhigh`, `max`), verified 2026-10-06 (insight scope
`model-selection`). Claim 4 and the section now describe that mechanism; the operator's
allocation by echelon and role (2026-10-05) is added as an advisory table. Routing policy
is unchanged. Prior marker, verbatim:

> **Rule version:** `0.6.3` — the `effort: max` row no longer names extended thinking, which Opus 5.5 does not toggle (GHI #1097); routing policy is unchanged.

### Changed 2026-09-25 at version `0.6.3` (GHI #1097)

The `effort: max` row read *"Opus + extended thinking"*. Opus 5.5 always
thinks and effort sets how much (`docs/governance/opus-tuning.md` § Adaptive
regulation), so the row now names `max` effort. Routing policy is unchanged.
Prior marker, verbatim:

> **Rule version:** `0.6.2` — the Claude model mapping follows the current catalog: `opus` → `claude-opus-5-5`, `fable` → `claude-fable-5-1` (GHI #1089); routing policy is unchanged.

### Changed 2026-09-24 at version `0.6.2` (GHI #1089)

The Claude mapping moved to the current catalog: `opus` → `claude-opus-5-5`
(Opus 5.5 card consumed, GHI #1089) and `fable` → `claude-fable-5-1`, which
the 2026-09-17 Fable 5.1 consumption (GHI #934) had left at `claude-fable-5`.
Routing policy is unchanged.

Lifted 2026-08-29 at version `0.5.1` (rule now at `0.6.0`).

> **Rule version:** `0.5.1` — discharges the fable-calibration pending note via the card consumption (GHI #751); routing unchanged. Prior `0.5.0` — adds the `fable` tier (operator ruling 2026-08-02: "It seems like we should incorporate fable for the cases and times"): Mythos-class judgment work — doctrine evaluation, design dialogues, adversarial review, system-card evaluation — under operator supervision. Fable is NOT the pipeline or mechanical default; initial effort calibration landed with the card consumption (GHI #751) — see `docs/governance/opus-tuning.md` § Fable (Mythos-class) calibration: start `high` not `max`, expect prompt-steerable overeagerness, and treat cyber-classifier fallback to a prior Opus tier as silent degradation. `skill_model` Literal and router test extended in the same commit. Prior `0.4.0` — adds operative claim 5 (subagent claims are relayed only with independent evidence), closing the relay gap the Claude Opus 5 System Card § 6.1.3 named: *"the model can relay claims from subagents to users without verifying them"*, with multi-agent coverage acknowledged as an unmeasured limitation of that card's whole audit. gzkit dispatches `narrator`/`implementer`/`quality-reviewer`/`spec-reviewer` and relays their output into ceremony evidence, so the gap was live here. Also retires the two-generations-stale model mapping (`opus` → `claude-opus-4-7`) and compresses it to one line. Prior `0.3.0` — renamed prohibited headings; lifted Rationale to expansion doc (OBPI-0.0.54-04 shape conformance pass).

### Lifted 2026-10-17 at version `0.7.1` (rule now at `0.7.2`)

The version banner as it stood, lifted verbatim to keep the per-turn banner to its one-sentence rationale (drydock RO-1 act d):

> **Rule version:** `0.7.1` — § Do Not no longer offers prompt-level effort as the alternative to a hardcoded model ID, which claim 4 (0.7.0) declares inert, and its example no longer names a superseded model (found by the rule-conflict audit, maintenance visit E, 2026-10-10). Routing policy and claims unchanged. Prior history, including `0.7.0`: [Rule Version History](rule-version-history.md#model-selectionmd).

## `mx-mode.md`

### Changed 2026-12-10 at version `1.19.0` (act 4, the return to service package)

Prior `1.18.0` banner, verbatim: *"W35's contract amendment (operator, 2026-12-07, verbatim: *"yes, ratified"*): the operator rules entry and exit and the agent acts through the skill (W47), the exit holds the marker until the handback is ratified (W48), every task is one commit and the maintenance record succeeds the closed passage log (W37, W50)"*. Binding rules changed: `gz mx enter` requires `--rts`, the drydock reads its contract from an incident's package and the hangar opens under a check level's, and the close names the package (contract § Rulings of 2026-12-10, act 4, operator *"A"* to each decision; GHI #1303). The advisory note keeps GHI #1304 alone.

### Changed 2026-12-07 at version `1.18.0` (W35's contract amendment)

Prior `1.17.0` banner, verbatim: *"§ Do Not's exit clause follows the ratified doctrine: exit waits on lines graded *blocks return to service*, and the handback transfers the rest (RP-7 held ruling H8, operator, 2026-11-13: *"A: Reword to doctrine"*)"*. Binding rules changed: who opens and closes (W47), the exit's order (W48), the record per task and the closed passage log (W37, W50), and *list of discrepancies* for the retired *punch list* (U10).

### Changed 2026-11-13 at version `1.17.0` (RP-7 held ruling H8)

Prior `1.16.1` banner, verbatim: *"three facts corrected: the floor-pinned list names `authorship`, the unregistered-name fallback is the validate surface's, and the ledger's corrective route is `gz ledger correct` (operator, 2026-11-08: *"fix what is stale"*)"*. Superseded on the operator's *"A: Reword to doctrine"*: § Do Not read *"Do not exit the hangar while any detectable defect remains unfixed"*, a zero-defect exit that `safe-mode-doctrine.md` replaced when it made the handback a transfer of custody (decision C12, 2026-10-27) and ruled hangar and drydock synonyms (2026-11-03). The clause now waits on lines graded *blocks return to service* and names the handback as where the rest goes. The `gz-mx` skill's matching line moved with it (1.10.2).

### Changed 2026-11-08 at version `1.16.1` (stale clauses corrected)

Prior `1.16.0` banner: *"out of service is one state decided by the alarm test, with a return to service package and care with the governors off (repair-work-organization, 2026-11-03)"*. The rules validity review (`.gzkit/chores/instructions-files-diet/proofs/rules-validity-D-2026-11-08.md`, clauses M9, M15, M17) found three facts incomplete: the floor-pinned-by-LEVEL list omitted `authorship`, which § Opting a guard names as its precedent; *"An unregistered guard name resolves CRITICAL"* held on the validate surface only; and the corrective-action primitive the ledger clause pointed to exists as `gz ledger correct`. Each is corrected to the code (operator, 2026-11-08: *"fix what is stale"*). Binding rules unchanged.

### Changed 2026-11-03 at version `1.16.0` (operator rulings)

§ Out of service is new: out of service is one state decided by the alarm test, hangar and drydock
are synonyms, every opening has a return to service package whose close is the return to service,
and the work takes care with the governors off (`docs/rnd/repair-work-organization.md`, signed off
*"yes, read in full - fund"*, row 4 *"row 4 is go"*). The mechanism still reads `--level` until
GHI #1304, and `gz mx enter` asks for no package until GHI #1303.

### Changed 2026-10-31 at version `1.15.0` (operator rulings)

§ Honor the marker now states the one reading of the condition, `gzkit.mx.marker.condition`, which
reverses the presence-only reading (`docs/rnd/contractor-kit.md`, decision *the condition is on
only when the marker is present, readable, ledger-bound and not exiting*, operator: *"A"*). Readers
that raise protection keep presence, the marker names the level, and `gz mx repair` is the recovery
(`docs/governance/harbor-1273-mx-signal-review.md`, operator: *"a"*, *"a"*, *"b"*). CI's report-only
job is named (*"report only, decide within #1273"*).

### Changed 2026-10-28 at version `1.14.1` (wording)

The contract's § Punch list is renamed its § List of discrepancies, by the contractor-kit ruling *"the punch list becomes
the list of discrepancies"* (`docs/rnd/contractor-kit.md`, row 4; operator, verbatim: *"fund, yes to 2 and 4"*). The two
references in § Safe mode follow it. Binding rules unchanged.

### Changed 2026-10-27 at version `1.14.0` (operator correction)

Safe mode had switched every alarm hook off (ruling 2026-10-25), and lint debt from `757ddea7e` waited on the RO-0
punch list for the exit. The operator corrected that, verbatim: *"i think, even during repairs or contruction,
somebody sweeps up the shop floor every night. The point is, it is too strivt to disable linting during safemode
drydock/mx hangar. We are writing/changing code and that deserves"*, then chose *"Sweep + all fast static"*. Lint and
the fast static checks (the `Lint` and `Complexity ceiling` steps; the `complexity_ceiling`, `bullet_retention`,
`surface_weight` and `pointer_anchors` scopes) are floor-pinned by LEVEL; their hooks leave the alarm switch, and a
whole-tree `gz lint` runs at every push. Witness: `tests/mx/test_alarms.py::TestFastStaticStaysArmed`.

Lifted 2026-08-29 at version `1.3.0`; `1.4.0`, `1.5.0` and `1.5.1` lifted 2026-10-16; later versions are recorded below as they land (rule now at `1.10.0`).

> **Rule version:** `1.5.1` — § Safe mode points at its doctrine and its contract template, entrenched on the operator's ruling of 2026-10-16 (*"keep these metaphor entrenched in canon"*). Prior `1.5.0` and earlier lifted to [Rule Version History](#mx-modemd). Binding rules unchanged.

> **Rule version:** `1.5.0` — the marker carries a mode: `mx`, the hangar, and `safe`, the martial-law toggle that suspends ceremony under a contract and demotes no guard (operator ruling 2026-10-16, GHI #1244). Prior `1.4.0` and earlier lifted to [Rule Version History](#mx-modemd). Binding rules unchanged for the hangar; § Safe mode is new.

> **Rule version:** `1.4.0` — diet pass under GHI #921 (operator ruling 2026-08-29, *"we are compressing everything and anything that the agent can consume"*). Version history lifted to [Rule Version History](#mx-modemd). Binding rules unchanged.

> **Rule version:** `1.3.0` — adds § Opting a guard into the floor, which names the two opt-in mechanisms and the choice between them. `1.2.0` said only that *"a new guard inherits demotion by default and must opt into the floor explicitly"* and never said HOW — while `checkpoint.resolve` offers two routes that differ in reversibility: NAME (`GATE5_INVARIANTS` membership, a Boundary Invariant #3 one-way door, forbidden for a narrower proxy per § Consequences/Negative #7) and LEVEL (emit CRITICAL, reversible). Measured 2026-08-22 against `_GUARD_META`: four of six pre-commit guards survive an open hangar and they do it BOTH ways — `ledger` and `gate5-attestation` by name, `post-authoring-src-commits` and `enforcement-floor` by level — so the roster could not be read without tracing the resolver. The reasoning existed and was correct; it lived in a commit body. `84519da5` (GHI #852) derived it at fix time and recorded it there, which is the settled-twice-recorded-nowhere shape `governance-core.md` `0.13.0` names: both wrong answers are locally plausible, so re-deriving it is a coin flip rather than a delay. Also records the operator ruling of 2026-08-22 that the Stage-2 production-code fence's pin is permanent (GHI #855), and that an unregistered guard name resolves CRITICAL rather than advisory. Prior `1.2.0` — § Honor the marker now names BOTH enforcement surfaces, and
> `paths:` reaches the second one. The clause said "most guards drop to advisory" without
> qualification while the demotion reached only `gz validate` scopes and the `gz check` step
> layer; the pre-commit guards in `src/gzkit/hooks/guards.py` each self-decided fatality with a
> bare `return 1`, which is verbatim the "named coverage defect" of ADR-0.0.74 BI#2. Measured
> 2026-08-22: **zero** checkpoint consumers anywhere under `src/gzkit/hooks/`, so an open hangar
> had no authority over one of the two surfaces governance is enforced on — while `gz mx --help`
> advertised the hangar so "the operator can repair governance itself" and offered
> `gz mx enter --reason "repair ledger"` as its worked example. Third recurrence of one class:
> GHI #638 (the `gz check` step layer), GHI #651 (the enforcement floor demoting inside the
> hangar), now GHI #843. The root is an inventory gap ADR-0.0.74 Negative #6 predicted in its own
> words — *"a funnel that forgets it silently stays hard"* — because the funnel inventory
> OBPI-0.0.74-02 shipped enumerates `validate_cmd` and nothing else. Closed by GHI #843: one seam
> over one registered inventory in `guards.py`, fenced by
> `tests/test_hooks_guards.py::TestMxCheckpointSeam`, which fails when a `forbid_*` guard is added
> without a checkpoint entry. Prior `1.1.0` — Movement C family closure, rules arm: § Honor the marker now
> names the mechanical witness it has had since OBPI-0.0.74-17/-20. The scorecard scored this
> clause **Promotable** on the premise that "the marker-check is structural (file exists/not)"
> and liveness was advisory — a description of the rule's state *before* `checkpoint.resolve`,
> `disposition`, and 45 covering tests across five modules landed. Nothing was built to close
> this row; the score had simply not been revisited when its own mechanism arrived, which is
> how a Promotable row outlives the reason it was Promotable. Re-scored **Mechanical** at
> `docs/governance/advisory-rules-audit.md` row 62. Prior `1.0.1` — marker path aligned to
> `.gzkit/mx.json`; `e2d38c3c0` bumped the
> HTML marker only (GHI #650). Prior `1.0.0` — initial authoring under ADR-0.0.74 (OBPI-0.0.74-08).

### `1.9.0` (2026-10-18)

Adds the per-contract debt clause to § The lease. Debt aged from the open session's own
`mx_session_opened`, so the drydock's close-and-reopen of 2026-10-18 (session `696ca9a4`
closed at 16:49:57Z, `e6800367` opened eight seconds later under the same contract) dropped
debt from WARNING at over 31 h to zero while every guard stayed advisory (GHI #1258). The
operator selected *"Per contract (Rec.)"*. **Binding rules changed:** debt now ages from the
first safe-mode open under the session's contract; the lease stays per session. Prior banner
(`1.8.0`): *"safe-mode entry pins its contract in the ledger and each committed contract
edit is booked (operator ruling 2026-10-18)."*

### `1.8.0` (2026-10-18)

Adds the contract pin to § Safe mode. The safe-mode entry of 2026-10-17 recorded only the
contract's path; the contract was rewritten three hours later and edited nine times while
the session stayed open, so the ledger could not say which suspensions and exit conditions
were in force. Measured against maxim 14 of the operator's Bodies of Knowledge note, the
operator selected *"Hash at entry + amend event"*. **Binding rules changed:** none removed;
the entry event and the commit-locus recorder now record the contract. Prior banner
(`1.7.0`): *"adds § The lease: hangar expiry is booked and announced, never evicted, and exit
holds the marker through its re-run (operator ruling 2026-10-18, GHI #1257)."*

### `1.7.0` (2026-10-18)

Adds § The lease. GHI #1257 found three of the four MX hardening guards with no runtime
caller, so a hangar past its lease raised no signal; the only 24-hour event was the reaper
removing its lock, which ended nothing because the marker kept the session open. The
operator ruled that the hangar and the token block share one lifecycle and that expiry is
booked and notified, never evicted. **Binding rules changed:** the lease clause is new; the
hangar's TTL is the session lock's, and exit holds the marker through its re-run instead of
deleting it. Prior banner (`1.6.1`): *"version narrative lifted to Rule Version History;
binding rules unchanged."*

### Lifted 2026-10-17 at version `1.6.0` (rule now at `1.6.1`)

The version banner as it stood, lifted verbatim to keep the per-turn banner to its one-sentence rationale (drydock RO-1 act d):

> **Rule version:** `1.6.0` — safe mode lowers every guard outside the floor to advisory while its marker is open, as the hangar does (operator ruling 2026-10-17, R6, verbatim *"A on all five"*); `hangar_demotes` is true for either mode and the pipeline gate honors the marker. **Binding rules changed:** the safe-mode strength clause of `1.5.2`. Prior `1.5.2` and earlier lifted to [Rule Version History](rule-version-history.md#mx-modemd).

## `security-sensitivity.md`

### Changed 2026-11-13 at version `0.7.0` (RP-7 held ruling H4)

Prior `0.6.2` banner, verbatim: *"the frontmatter-read citation, the MX trigger and the GHI #682 status match the code and the tracker (operator, 2026-11-08: *"fix what is stale"*)"*. Superseded on the operator's *"A: Add checklist now"*: `gz obpi complete` reads the walkthrough checklist from a `Walkthrough checklist` heading in this rule, and the rule had none, so every security walkthrough rendered an empty checklist (RP-7 finding F3). The section now lists surface enumeration, receipt confirmation and classification confirmation; the co-presence proxy gate is dropped, since ADR-0.0.36 removed the TTY gate it belonged to. The `security` scanner slot stays empty and is F3's remaining build.

Prior `0.6.1` banner: *"version narrative lifted to Rule Version History; binding rules unchanged."* Superseded 2026-11-08 by `0.6.2` (operator: *"fix what is stale"*): § Registry contract cites the frontmatter read at `src/gzkit/commands/validate_sensitivity.py` (it named `validate_cmd.py`); clause 3's trigger is the marker condition (it read *"When `.gzkit/mx.json` exists"*); and GHI #682 is recorded closed 2026-07-24 (it read *"two post-cutover briefs currently failing"*). § Heightened walkthrough and clause 3's demotion claim were left for an operator ruling.

Lifted 2026-08-29 at version `0.5.1` (rule now at `0.6.0`).

> **Rule version:** `0.5.1` — aligned the MX-marker path in § 3 to code truth: the hangar marker file is `.gzkit/mx.json` (`src/gzkit/mx/marker.py:29`), not `.gzkit/mx-active` (GHI #650). Prior `0.5.0` — named two unenforced surfaces the rule had been asserting as binding (Pass A conflict-matrix rows 22 and 23, run 2026-07-16). The auto-detect floor's "escape is fail-closed" language silently does not hold inside the MX hangar — `sensitivity` is not in `GATE5_INVARIANTS`, so the scope resolves ADVISORY and its exit-3 errors are dropped; the demotion is deliberate (a fail-closed sensitivity scope would lock the hangar against the briefs an operator enters it to repair — GHI #682) but was unannounced. The § Registry contract's self-bootstrapping clause presupposes an editing brief, which the operator-canon direct-fix path never has, leaving the floor unenforced on the path canon mandates. Both are now stated rather than implied. Prior `0.4.0` — GHI #625: the auto-detect floor now fails closed (`sensitivity-floor-violation`, exit 3) on an *omitted* declaration over a registered overlap, not only on a *wrong* one; pre-cutover briefs are grandfathered via `data/sensitivity_floor_grandfather.json`. Prior `0.3.2` — renamed prohibited `## Anti-patterns` heading → `## Do Not` (OBPI-0.0.54-04 shape conformance pass).

### Lifted 2026-10-17 at version `0.6.0` (rule now at `0.6.1`)

The version banner as it stood, lifted verbatim to keep the per-turn banner to its one-sentence rationale (drydock RO-1 act d):

> **Rule version:** `0.6.0` — diet pass under GHI #921 (operator ruling 2026-08-29, *"we are compressing everything and anything that the agent can consume"*). Version history lifted to [Rule Version History](rule-version-history.md#security-sensitivitymd). Binding rules unchanged.

## `skill-surface-sync.md`

### Changed 2026-11-14 at version `0.15.0` (GHI #1328)

Prior `0.14.1` banner, verbatim: *"§ Surface layout describes the drift report sync actually gives, and the classifier gives `project_local` to skills as well as chores (operator, 2026-11-08: *"fix what is stale"*)"*. Superseded on the operator's *"A: Generate from canon"*: `.claude/agents/*.md` were authored by hand beside their canonical bodies in `.gzkit/agents/`, sync did not write them and `gz validate --surfaces` did not read them, so an edit to one copy drifted unseen. `gz agent sync control-surfaces` now generates each registered role's Claude body from canon, keeping its frontmatter, as it already did for the Codex copy; `.claude/agents` joins the parity check's roots, so rule 4 binds the Claude copies too.

Prior `0.14.0` banner: *"§ Retirement policy now covers rules as well as skills (operator, 2026-11-08: "Yes, policy first")"*. Superseded 2026-11-08 by `0.14.1` (operator: *"fix what is stale"*). The rules validity review (`.gzkit/chores/instructions-files-diet/proofs/rules-validity-D-2026-11-08.md`, clauses Y9 and Y17) found § Surface layout describing a version-comparing drift report sync does not make (*"If sync reports a mirror ahead of canonical … use the git timestamp"*), and the classifier table marking `project_local` *(chores only)* while `_classify_skill_file` gives it to skills that declare `project_local: true` (GHI #915). Both now state the code; the `package_only` row also names a retired skill. Binding rules unchanged.

Prior `0.13.1` banner: *"version narrative lifted to Rule Version History; binding rules unchanged."* Superseded 2026-11-08 by `0.14.0`, which extends § Retirement policy to rules.

### Lifted 2026-09-17 at version `0.12.0` (rule now at `0.13.0`)

Diet pass under GHI #921 (operator: "A" on the full before/after, 11,719 B → 5,785 B). Binding rules unchanged. Lifted verbatim as dated records — the `0.12.0` note, rule 2's GHI #307/2026-07-21 history, § Procedure, § Version discipline, § Conflict resolution, § Do Not, and the class-classifier declaration narrative:

> **Rule version:** `0.12.0` — diet pass under GHI #921 (operator ruling 2026-08-29, *"we are compressing everything and anything that the agent can consume"*). Version history lifted to [Rule Version History](#skill-surface-syncmd). Binding rules unchanged.

2. **Bump the version on every edit.** Increment the version marker before saving. The marker differs by surface:
   - **Skills** carry the marker **nested under `metadata:`** as `metadata.skill-version`, a quoted `X.Y.Z` string. That exact key is what `skills_audit.py` and `sync_skill_validation.py` read; a top-level `skill-version:` sibling of `name:`/`owner:` is invisible to both and was silently unvalidated on 11 skills until GHI-less direct fix 2026-07-21. Presence is enforced (`SKA-METADATA-SKILL-VERSION-MISSING`, blocking) alongside the pre-existing format check.

     ```yaml
     metadata:
       skill-version: "0.3.0"
     ```
   - **Rules** carry a body-level `<!-- rule-version: X.Y.Z -->` HTML comment immediately after the frontmatter, plus a visible `> **Rule version:** \`X.Y.Z\`` block quote with a one-sentence rationale. The rule frontmatter schema (`RuleFrontmatter` in `src/gzkit/rules/__init__.py`) is `extra="forbid"` and rejects a `skill-version:` key on rule files — that is intentional. The "skill-version" name on a non-skill artifact was a doctrine smell; the body-level marker resolves it.

### Lifted 2026-10-17 at version `0.13.0` (rule now at `0.13.1`)

The version banner as it stood, lifted verbatim to keep the per-turn banner to its one-sentence rationale (drydock RO-1 act d):

> **Rule version:** `0.13.0` — diet pass under GHI #921: the GHI #307/#921 histories, the version-discipline and conflict-resolution tables and the class-classifier narrative lifted to [Rule Version History](rule-version-history.md#skill-surface-syncmd) and [Skill-Surface-Sync Rationale](skill-surface-sync-rationale.md). Binding rules unchanged.

## Procedure

1. Edit the canonical file under `.gzkit/skills/` or `.gzkit/rules/`
2. Bump the version marker for the surface:
   - Skill: increment `skill-version:` in frontmatter
   - Rule: increment both the `<!-- rule-version: X.Y.Z -->` HTML comment and the visible `> **Rule version:** \`X.Y.Z\`` block quote
3. **Skills only:** update `last_reviewed:` to today's date (YYYY-MM-DD) in the same edit as the `skill-version` bump (non-negotiable rule #6)
4. Run `uv run gz agent sync control-surfaces`
5. Verify sync output shows no stale or divergent mirrors
6. If sync reports stale mirror-only paths, follow the recovery in `/gz-agent-sync` skill documentation

## Version discipline

| Change type | Bump | Example |
|-------------|------|---------|
| GovZero framework major release | Major | 6.0.0 -> 7.0.0 |
| Governance rule or procedure change | Minor | 6.0.0 -> 6.1.0 |
| Tooling, template, or wording fix | Patch | 6.0.0 -> 6.0.1 |

The same bump table applies to both skills (frontmatter version) and rules (body-level version). The marker location differs; the semver semantics do not.

## Conflict resolution

When sync detects a version mismatch between canonical and a mirror, resolve via:

| Signal | What it tells you | How to check |
|--------|-------------------|--------------|
| Version marker (semver) | Intentional edit sequence | Skill: parse frontmatter `skill-version`. Rule: parse body `<!-- rule-version: ... -->` |
| Git commit hash / timestamp | Physical edit recency | `git log -1 --format=%H -- <path>` |

**Resolution rules:**

- **Mirror version > canonical version:** An agent edited the mirror directly. Promote the mirror content to canonical, then sync. The higher version wins.
- **Mirror version == canonical version, content differs:** An agent edited the mirror without bumping the version. Use git commit timestamp to determine recency; flag for human review.
- **Canonical version > mirror version:** Normal state — sync propagates canonical to mirrors.

Version is the primary signal (intentional semantic ordering). Commit hash is the tiebreaker (physical recency when versions match but content diverges).

## Do Not

- Do not edit a skill without bumping its `skill-version` frontmatter
- Do not edit a rule without bumping its body-level `<!-- rule-version: ... -->` marker (and the visible block quote)
- Do not add `skill-version:` to rule frontmatter — the schema rejects it (GHI #307); use the body-level marker instead
- Do not edit `.claude/rules/` directly — sync overwrites it from `.gzkit/rules/`
- Do not edit `.claude/skills/` directly — edit `.gzkit/skills/` and sync
- Do not manually copy skill files between surfaces — use the sync command
- Do not skip sync because "both files look the same" — sync also updates manifests, registrations, and vendor-specific rendering

## Do Not

- Do not edit a skill without bumping its `skill-version` frontmatter
- Do not edit a rule without bumping its body-level `<!-- rule-version: ... -->` marker (and the visible block quote)
- Do not add `skill-version:` to rule frontmatter — the schema rejects it (GHI #307); use the body-level marker instead
- Do not edit `.claude/rules/` directly — sync overwrites it from `.gzkit/rules/`
- Do not edit `.claude/skills/` directly — edit `.gzkit/skills/` and sync
- Do not manually copy skill files between surfaces — use the sync command
- Do not skip sync because "both files look the same" — sync also updates manifests, registrations, and vendor-specific rendering

**Declaring a chore project-local (GHI #728).** Add `"projectLocal": true` to its
entry in `.gzkit/chores/registry.json`. All three consumers read the one
declaration through `_classify_chore_file`, and the shipped `registry.json` is
**filtered** on export — the wheel must never advertise a chore whose files it
does not carry, or `gz init` registers a slug an adopter cannot resolve and
`gz chores doctor` reports it MISSING. The property must be DECLARED, not
inferred: `_classify_doctor_slug` derives its PROJECT-LOCAL label from absence
from the wheel, which is the state sync itself overwrites.

The `gz validate --distribution` validator consults the per-surface
classifiers (`_classify_<surface>_file` helpers) to exempt `package_only`
files from `ON_DISK_NOT_INCLUDED` errors; `sync_pkg_surfaces` consults them
to skip non-canonical files when propagating `.gzkit/ → src/gzkit/`.


Lifted 2026-08-29 at version `0.11.0` (rule now at `0.12.0`).

> **Rule version:** `0.11.0` — GHI #728: adds the chores-only `project_local` content class and the declaration protocol. `.gzkit/chores/AGENTS.md` declared project-local-only slugs as a real category (REQ-0.0.21-09-06) but nothing implemented it, so a chore authored only under `.gzkit/chores/` was copied into the wheel by sync and scaffolded into every adopter by `gz init`. The property is now DECLARED in `registry.json` rather than inferred from absence — the inference `gz chores doctor` used is the exact state sync overwrites. Prior `0.10.1` — diet pass (operator ruling 2026-08-02): lifted bootstrap-semantics narrative, retirement-policy rationale, and the class-classifier reference tables to `docs/governance/skill-surface-sync-rationale.md`; every non-negotiable rule and binding core retained verbatim. Prior `0.10.0` — names `metadata.skill-version` as the canonical spelling and records that presence is now enforced. Rule #2 said only "`skill-version:` in YAML frontmatter (validated by the skill schema)", which was true of neither half: no skill schema exists, the audit checked *format when present* and never presence, and the unstated nesting let two spellings coexist — 57 skills nested under `metadata:`, 11 at top level, where both validators were blind to them. The rule's own conflict-resolution procedure names the version as "the primary signal", so the drift disarmed the procedure the same rule prescribes. Prior `0.9.0` — renamed prohibited headings; lifted Rationale to expansion doc (OBPI-0.0.54-04 shape conformance pass).

## `tests.md`

### Changed 2026-11-26 at version `0.29.2` (GHI #1374)

Prior `0.29.1` banner, verbatim: *"the mutation engine and the cognitive scorer are now the `gz-mutation-witness` and `gz-mindload` libraries (operator, 2026-11-21: "they need to migrate as libraries")"*. Superseded when § TASK-Driven Workflow's direct-fix steps dropped their opening precedent check (`git log --since='60 days ago' --oneline --grep='^fix('`): the operator dropped that criterion from defect-fix routing on 2026-09-17, because a GHI always authorizes direct repair (`defect-fix-routing.md`), and the steps now route per `AGENTS.md` § Defect-fix routing. Binding rules otherwise unchanged.

### Changed 2026-11-21 at version `0.29.1` (the tool extraction)

Prior `0.29.0` banner, verbatim: *"three § Hexagon tests clauses are gated by `gz validate --hexagon-tests` (RP-7, rulings of 2026-11-13)"*. Superseded when the mutation engine and the cognitive scorer are now the `gz-mutation-witness` and `gz-mindload` libraries (operator, 2026-11-21: "they need to migrate as libraries").

### Changed 2026-11-13 at version `0.29.0` (RP-7, change order of 2026-11-12)

Prior `0.28.0` banner, verbatim: *"adds § Hexagon tests and narrows `behave` to outward-facing contracts, from the hexagonal specification run (operator, 2026-11-12: "tests.md")"*. Superseded when `gz validate --hexagon-tests` landed (`f8d1a8f14`, `d6eb328eb`): § Hexagon tests said its checkers were unbuilt and each clause advisory; fakes only, the labels and `@covers` are now gated, and the section states the rulings of 2026-11-13 that bound them: regions including the adapters (*"Regions incl. adapters"*), the kernel excluded (*"Exclude the kernel"*), the outer-edge exception per patch target (*"Per patch target"*), and the fake-adapter declaration as a module comment (*"Module comment marker"*).

### Changed 2026-11-12 at version `0.28.0` (R&D run hexagonal-specification, disposition row 4)

Prior `0.27.4` banner, verbatim: *"§ Two runners no longer sends every real subprocess to `behave`, since unit tests spawn `git` under `_isolated_git_env()` (operator, 2026-11-08: "fix what is stale")."* Superseded on the operator's *"tests.md"*: § Hexagon tests carries the run's five test-discipline rulings (fakes only, the labels, `@covers` on every hexagon test, one test per REQ and variant, one recipe per artifact), each advisory until its checker lands; `behave` is narrowed to outward-facing contracts in the operator's wording and cites requirements-model § 10; § General Rules points the `unittest.mock` fixture to the hexagon exception. Scorecard rows 37c and 91 to 91d added.

### Changed 2026-11-08 at version `0.27.4`

Prior `0.27.3` banner: *"§ Run / Verify lints with `gz lint --fix`, Ruff's verdict against `data/ruff_baseline.json` (RO-9 tranche 4)."* Superseded under the operator's *"fix what is stale"*: § Two runners said `unittest` mocks its subprocess boundaries and that "anything needing a real subprocess lives here [`behave`]", while the rule's own § General Rules and the unit tier spawn real `git` under `_isolated_git_env()` (`TestEveryGitSpawnIsInsideTheBoundary`). The row now says a real subprocess is permitted under that boundary.

### Changed 2026-10-23 at version `0.27.3`

§ Run / Verify's lint step is `uv run gz lint --fix` in place of `uv run ruff check . --fix`. Ruff selects `ALL` under RO-9 tranche 4, and its verdict is `gz lint`'s against the counted baseline `data/ruff_baseline.json` (operator rulings 2026-10-23); bare `ruff check` now reports every held finding and exits 1 on a tree the gate passes. Binding rules unchanged.

### Changed 2026-09-25 at version `0.26.6`

The operator's [Magna Carta hierarchy amendment](build-to-1.0-campaign-2026-09-20.md#amendments-2026-09-25)
separates durable catalog requirements from bounded work assignments. § TASK-Driven
Workflow now distinguishes that authority from the current brief-local REQ/TASK
identifier and proof lineage. Task trailers, REQ kinds, proof channels, TDD, BDD,
coverage and human acceptance obligations remain in force. Catalog runtime and
identifier migration are not implemented by this wording change.

### Changed 2026-09-23 at version `0.26.5` (GHI #1088)

Plain `gz check` became the per-change gate (the `change` scope, without
`Behave` or `Preflight`) and records the reuse fingerprint; `gz check --full` is
the full sweep, and CI runs it. § Two runners states the new scopes. `0.26.4`,
the same day, had described the old ones: a full default sweep and a `prepush`
scope that dropped `Behave` but could not record.

### Clarified 2026-09-23 at version `0.26.4`

§ Two runners said "Both tiers must pass for `gz check`", which read as
binding `behave` to every change after the Gate Covenant bound it to the
heavy lane (commit `45e82992b`). The sentence now names the scopes as
`data/check_step_scopes.json` declares them: the full sweep and CI run both
tiers, the pre-push and `--fast` scopes drop `Behave`. No runner, scope or
obligation changed.

### Clarified 2026-09-19 at version `0.26.3` (GHI #1047)

The empty smoke-tier claim now states the opt-in boundary established by GHI
#724 and `ce234a0fb`: absent/false `smoke.required` gives advisory success; true
gives a policy breach. No runtime policy or budget changed. Version `0.26.2`
had clarified the default unit-only behavior and explicit BDD selector under
GHI #1042; those obligations remain unchanged.

### Lifted 2026-09-17 at version `0.25.0` (rule now at `0.26.0`)

Diet pass under GHI #921 (operator: "A" on the full before/after, 24,015 B → 10,551 B). Binding rules unchanged; measured instances, histories and the mutation-sweep example moved to [Tests — Rationale](tests-rationale.md#lifted-2026-09-17-from-testsmd-0250-diet-pass-ghi-921). The `0.25.0` note, verbatim:

> **Rule version:** `0.25.0` — GHI #1008 reads a `( … )` or `{ …; }` group as ONE command in § Verification exit-code integrity: a grouped verifier is masked or escaped on the same terms as a bare one, with shell state and errexit scoped the way the shell scopes them. Prior versions lifted to [Rule Version History](#testsmd). Binding rules unchanged except as stated.


Lifted 2026-08-29 at version `0.18.0` (rule now at `0.19.0`).

> **Rule version:** `0.18.0` — GHI #856: refreshes § Full unit tier's measured figures and scopes the parallelism sentence to the budget it governs. The old figures (268.1s / 7497 tests serial, 71.4s across 32 processes) dated from `0.13.0` and were **two generations stale on both halves** — re-measured 2026-08-27 at `2c81cb7d` on a 10-core host: 144.23s serial and 41.34s parallel over 8,912 tests. Worse than stale, the sentence *"parallelism does not rescue it"* was routinely read as a general ruling against parallel execution, which it never was: it justifies why the **60s smoke budget** belongs to a subset, and says nothing about attestation. That misreading is now load-bearing in the other direction — `CANONICAL_STEP_COMMANDS["unittest"]` runs `unittest-parallel` as of the same GHI, so a rule read as forbidding parallelism would contradict the canonical "Tests pass" invocation. Figures are restated as a DATED RECORD per `.claude/rules/governance-core.md` § Non-negotiable rules (a value in a Markdown doc is illustrative, never authoritative); the enforced budget stays `uv run gz smoke`. No binding rule changed. Prior `0.17.0` — operator ruling 2026-08-11: settles the repo-wide `[kind]` tag case. Both readers have always been `re.IGNORECASE`, so the split was never a correctness defect — but three documenting surfaces disagreed and one contradicted *itself*: `docs/governance/req-scope-discipline.md` gave lowercase at § The invariant and UPPERCASE at § Tag syntax, so an agent consulting the canonical expansion got both answers from one document and the question recurred per brief. Case-insensitivity is now stated where it binds, UPPERCASE is named as the authored form (597 of 967 tags, the `gz-obpi-specify` authoring skill, and AGENTS.md prose all already use it), and the 370 lowercase tags across 55 briefs are declared correct and explicitly out of scope for rewriting — a ~970-tag sweep for zero mechanical gain is what DO IT RIGHT #11 forbids. No binding rule changed; a question that had no authority now has one. Prior `0.16.0` — GHI #567 Move 2(b): adds the horizontal-slicing prohibition to § Red-Green-Refactor. The section already prescribed the vertical rhythm ("One test → one observed RED → …") but never named the shape that violates it, so the most common real-world deviation — author every test for a brief, then every implementation — had no name in the rule an agent could be held to. Articulates WHY the batch shape fails rather than only that it does: assertions written against an implementation you are about to write record intent rather than REQ semantics, and a RED arriving with ten other REDs is not evidence about any one of them. Framed as § The discriminator applied at authoring time, so the two clauses reinforce rather than restate. Advisory, and no mechanical witness is planned — authoring order leaves no artifact to inspect, and the RED witness that could prove it (`gz arb red`) is per-REQ by construction. Adopted from Matt Pocock's `tdd` skill via the external-catalog alignment scan. Prior `0.15.0` — Movement C family closure, rules arm: § Eval-awareness corollary and § Output-form fixture carve-out now state their advisory posture **in their own text**, and are re-scored `Judgment` at `docs/governance/advisory-rules-audit.md` rows 71 and 69. Both had sat in the forbidden third state — a discipline declared with no mechanical witness and no statement that none is coming — which is the family GHI #537 named. Neither is being demoted for convenience: the corollary's promotion path (a name-shape scan over `tests/**`) was scored tractable for months and never built because nothing has been observed for it to catch, and the carve-out's path ("flip the `gz test-shape` arm closed once the declared-marker backlog drains") would fail-close the whole legacy corpus at once, which is why the arm was left open. Under the scorecard's § Recommended promotion order freeze (2026-06-08, opt-in-with-justification) a backlog draining is not the observed-drift evidence a new fail-closed check requires. Re-scoring without this text edit would have been laundering (operator ruling 2026-08-08). Prior `0.14.0` — GHI #589: § Verification exit-code integrity is now MECHANICAL, not prose. It had been binding since `0.8.0` and enforced by nothing — scored **Promotable, unenforced** at `docs/governance/advisory-rules-audit.md` row 66, and the highest-frequency observed violation class in agent sessions, whose failure mode is a confident false green that then gets relayed as attestation evidence. The `verifier-pipe-gate.py` PreToolUse hook over `Bash` now refuses a verifier in any non-final pipeline stage; `set -o pipefail` and `${PIPESTATUS[0]}` opt out. Scoped by predicate rather than by the clause's named filters: the shell reports the last stage's exit whatever that stage is, so a `tail|head|grep` allowlist would have waved `gz check | cat` through — the enumerate-the-examples miss this codebase has now made three times on the resume gate's own allowlist. Prior `0.13.0` — GHI #724: the 60s ceiling now names the suite it governs, and that suite exists. It bound a "Smoke/BVT" tier — subset language for a subset that was never built — so it was read against the full unit tier and breached 4.5x (268.1s / 7497 tests) with no consumer reading the number. Adds § Smoke tier membership, declares the full tier explicitly unbounded (its runtime ratchets with the REQ set by design, so a constant ceiling over it can only be breached), and points the budget at `uv run gz smoke`, which fails closed on breach AND on an empty tier — an empty subset satisfies any budget trivially. Parallelism is ruled out by measurement, not preference: 71.4s across 32 processes is still over. Prior `0.12.0` — GHI #538: pins the STRUCTURAL-FENCE proof-channel matrix row to the explicit OBPI-combination anchor token `(OBPI-NN[, OBPI-MM, …])`, making the parent-ADR `## Boundary Invariants` binding mechanical rather than heading-presence-only. The row previously said only "Parent-ADR `## Boundary Invariants` entry", which the resolver read as heading presence — a fence REQ passed while no invariant named its OBPI, so the proof could not say *which* invariant proved *which* fence. Syntax detail lives in `docs/governance/req-scope-discipline.md` § STRUCTURAL-FENCE; enforced by `resolve_fence_proof`. Prior `0.11.0` — GHI #571: lifts the *operational discriminator* into the hot-path rule rather than adding more prose. § 6f ("tests assert semantics, not strings") was slogan-shaped: memorable, with no test an agent could apply — the discriminating question lived only in `docs/governance/req-scope-discipline.md`. Adds § Unit-test purpose, § The discriminator (*if behavior changed but text did not, would this test fail?*), § Prefer structured assertion targets, the enumerated no-pytest forms, and the `# output-contract:` marker convention that `gz test-shape` reads. Extends the non-BEHAVIOR `@covers` prohibition to STRUCTURAL-FENCE (it previously named SUPPORT alone). Reconciles § RED evidence with the `arb-red-*` witness schema (GHI #642). Prior `0.10.0` — GHI #647: the SUPPORT proof channel's ledger arm is now path-specific. A bare event of the cited type no longer proves; an event must *cite the path*, or for `artifact_edited` (content authorship, never emitted for source `.py` files) the cited artifact must *exist on disk*. Closes the hollow gate where 4295 unrelated `artifact_edited` events satisfied any SUPPORT proof. 81 pre-cutover REQs snapshotted in `data/support_proof_grandfather.json` (shrink-only, waiver-ratchet-registered); 62 drained by the artifact-existence proof, 19 tolerated as `grandfathered-support`. Prior `0.9.0` — § Behave scenario tagging is now REQ-kind-aware (GHI #636): only BEHAVIOR REQs can require behave, and a BEHAVIOR REQ is satisfied by a scenario tag OR an `@covers` unit test; SUPPORT / STRUCTURAL-FENCE REQs are exempt by proof channel. This drains the deadlock where the gate demanded a `behave_coverage_waivers.json` entry that ADR-0.0.73's shrink-only waiver-ratchet forbids growing. Prior `0.8.0` — added § Verification exit-code integrity (GHI #589): never pipe a verifier through `tail`/`head`/`grep`; the shell reports the filter's exit, not the verifier's — read the ARB receipt `exit_status`. Prior `0.7.0` — producer reconciled to GHI #552: `gz git-sync` now stamps `Task: TASK-gz-git-sync` (previously only `Ceremony:`, which #552 stopped accepting on src/tests scope — leaving every sync commit silently non-compliant), and the direct-fix slug's `-#<ghi>` anchor is now OPTIONAL (operator moratorium on reflexive GHI-filing, 2026-06-01). Prior `0.6.0`: GHI #552 strict-mode — src/tests commits MUST carry `Task:`; `Ceremony:`/`Eval-feedback-source:` no longer substitute. Surfaces TASK as the leaf vertebra of the PRD → Constitution → ADR → OBPI → REQ → TASK → Attestation governance spine (per AGENTS.md § Workflow).

Lifted 2026-09-14 at version `0.23.0` (rule now at `0.24.0`).

> **Rule version:** `0.23.0` — GHI #977 adds § Isolation *Git fixture isolation*: every `git` a test spawns passes `env=_isolated_git_env()`, git's own repo-local variable set (`local_repo_env`) scrubbed at the fixture boundary. Measured 2026-09-07: a push from a linked worktree ran the pre-push `gz check`, the fixtures inherited the hook's absolute `GIT_DIR`, and `git init` in a temp dir re-initialised the hosting repository as bare while `git config` wrote the fixture identity into its shared config. MECHANICAL from the first landing — `tests/commands/test_common_fixtures.py::TestEveryGitSpawnIsInsideTheBoundary` fences every literal `git` argv under `tests/**`. Prior `0.22.0` — GHI #970 extends § Verification exit-code integrity to the `||` BRANCH: the branch announces a failure in output and replaces it in status, and the gate had honoured the announcement as if it were the report. Names the branch-local remedy (`set -e` is suppressed left of `||`), and tracks the two limits it declares rather than closes — the aggregate status (GHI #969) and the caught `&&` chain (GHI #971). Prior `0.21.0` — GHI #940 extends § Verification exit-code integrity to the SEQUENCE form: the clause was scoped to the pipe character while the shell reports the last *statement* just as it reports the last *stage*, so `verifier > log; tail log` read as compliant. Names the two non-interchangeable remedies (`pipefail` for a pipe, `set -e` for a sequence), the immediacy requirement on a `$?` read, and — declared rather than hidden — that the aggregate status is a floor a shell-level rule cannot lift. Prior `0.20.0` — adds § Mutation-sweep integrity (GHI #963): a failing mutant run is not a kill, sweeps report four outcomes, and every mutant runs with its own bytecode cache. Prior `0.19.0` diet pass under GHI #921 (operator ruling 2026-08-29, *"we are compressing everything and anything that the agent can consume"*). Version history lifted to [Rule Version History](#testsmd). Binding rules unchanged.

Lifted 2026-09-15 at version `0.24.0` (rule now at `0.25.0`).

> **Rule version:** `0.24.0` — GHI #971 closes the caught `&&` chain in § Verification exit-code integrity: what reports the status is the separator ENDING the verifier's AND-OR list, never its own terminator, and the gate now reads it — and a `$?` read after `&` (the background launch's status) no longer counts as an escape. Prior versions lifted to [Rule Version History](#testsmd). Binding rules unchanged except as stated.

Lifted 2026-10-11 at version `0.26.6` (rule now at `0.27.0`).

> **Rule version:** `0.26.6` — § TASK-Driven Workflow distinguishes independent catalog requirements from the current brief-local REQ/TASK lineage (operator hierarchy amendment, 2026-09-25). Rationale: [Tests — Rationale](tests-rationale.md); history: [Rule Version History](#testsmd).

Lifted 2026-10-11 at version `0.27.0` (rule now at `0.27.1`).

> **Rule version:** `0.27.0` — § Two runners: the per-change gate runs the tests a change touches, and the whole unit tier runs under `gz check --full` (operator ruling 2026-10-11, GHI #1191). Rationale: [Tests — Rationale](tests-rationale.md); history: [Rule Version History](#testsmd).

### Lifted 2026-10-17 at version `0.27.1` (rule now at `0.27.2`)

The version banner as it stood, lifted verbatim to keep the per-turn banner to its one-sentence rationale (drydock RO-1 act d):

> **Rule version:** `0.27.1` — § Two runners cites the scope declaration where it now ships, inside the package at `src/gzkit/check_step_scopes.json`, so every project that installs gzkit runs the same per-change gate (GHI #1192). Binding rules unchanged. Rationale: [Tests — Rationale](tests-rationale.md); history: [Rule Version History](rule-version-history.md#testsmd).

### Lifted 2026-11-27 at version `0.29.2` (rule now at `0.29.3`)

The version banner as it stood, lifted with its link rebased to this page (GHI #1415):

> **Rule version:** `0.29.2` — the direct-fix steps no longer open with the fix() precedent check, a criterion the operator dropped from defect-fix routing on 2026-09-17 (GHI #1374); version narrative in [Rule Version History](rule-version-history.md#testsmd).

## `token-block-discipline.md`

### `0.10.4` (2026-11-25)

Prior `0.10.3` banner: *"the register entry is an exchange record under `.gzkit/locks/exchange/`, never a session handoff, the 50 % warning names a surrender that works, and § Sub-Invariants 1 and 5 cite only the release code that exists (GHI #1359)."* The quoted 50 % warning drops "surrender with" to match the SessionStart line, which a compress-and-merge pass shortened when the heavy-state orientation fixture rendered 4042 B against its 4000 B budget (`tests/scripts/test_session_orientation.py`, found by the GHI #1369 full sweep; the overrun entered with `f7371db2a`). Binding rules unchanged.

### `0.10.3` (2026-11-25)

§ Sub-Invariants 1 and 5 named `lock_manager.release_lock()`, a function that does not exist; release lives in `obpi_lock_release_cmd` alone (independent review of GHI #1359, finding N1). Binding rules unchanged.

### `0.10.2` (2026-11-25)

Prior `0.10.1` banner: *"the reaping procedure, the 50 % warning text and the completion fallback now match `lock_manager.py`, `session_orientation.py` and the no-eviction ruling."* Superseded under GHI #1359, prompt-audit mechanism M3 (operator, 2026-11-25: *"proceed with M3"*; for the brief-owned surfaces, *"Fix now, record REQ-08 (Recommended)"*): the Doctrine Foundation and § Sub-Invariants 2, 5 and 6 called the register entry a "handoff document" or "completion handoff", although the three-subjects ruling and GHI #763 moved it to an exchange record under `.gzkit/locks/exchange/` that a session handoff never satisfies; the 50 % warning text told the holder to "hand off and release via gz-session-handoff", a route that releases nothing. **Binding rules unchanged:** the wording now names what `is_exchange_register_entry` and `release_lock()` already require.

### `0.10.1` (2026-11-08)

Prior `0.10.0` banner: *"an expired work lock is booked and announced, never evicted (operator ruling 2026-10-18)."* Superseded under the operator's *"fix what is stale"*: § Sub-Invariant 3 now describes the reap `lock_manager.reap_expired_locks()` performs (record, delete, `obpi_lock_released` with `force: true`; no `--abandon reaping:` release, no ledger statement about ordering); § Sub-Invariant 4 quotes the 50 % warning `session_orientation.py` prints; § Sub-Invariant 6 no longer leaves an unsurrendered lock "for TTL reaping", which the 2026-10-18 ruling retired.

### `0.10.0` (2026-10-18)

§ Sub-Invariants 3 and 4: an expired work lock is booked as `obpi_lock_lease_expired` and
announced, never evicted, and another agent's claim over it is refused. The operator ruled that
the hangar and the token block share one lifecycle and that expiry is booked and notified, then
selected *"Drydock act under RO-5 (Rec.)"*, *"Holder or your word (Rec.)"* and, for the attested
REQs that assert reaping, *"Amend in place (Rec.)"*. **Binding rules changed:** reaping now
applies only to the orphan `mx-session` lock; reaping before expiry with `--force` is gone with
it. Prior banner (`0.9.1`): *"version narrative lifted to Rule Version History; binding rules
unchanged."*

### Lifted 2026-09-24 at version `0.8.0` (rule now at `0.9.0`)

The three-subjects ruling was carried into the rule (GHI #1091). Lifted verbatim as a dated record:

> **Rule version:** `0.8.0` — diet pass under GHI #921: the landed-staging notes (OBPI-0.0.41-02/-03/-04), the blocklist-to-default-DENY history and the pre-GHI #764 section-misfiling record lifted to [Rule Version History](#token-block-disciplinemd); the stale `Generated by OBPI-0.0.41-01 — do not edit` marker removed (the rule has been edited seven times since). Binding rules unchanged.

### Lifted 2026-09-17 at version `0.7.0` (rule now at `0.8.0`)

Diet pass under GHI #921 (operator: "A" on the full before/after, 14,118 B → 7,049 B). Binding rules unchanged. Lifted verbatim as dated records — the `0.7.0` note, the landed staging notes and the two histories:

> **Rule version:** `0.7.0` — diet pass under GHI #921 (operator ruling 2026-08-29, *"we are compressing everything and anything that the agent can consume"*). Version history lifted to [Rule Version History](#token-block-disciplinemd). Binding rules unchanged.

**Staging:** OBPI-0.0.41-02 implements this as a warning-only precondition ("you're releasing without a register entry; this will become fail-closed in 0.0.41-03"). OBPI-0.0.41-03 flips to fail-closed enforcement.

**Attestation Language:** When OBPI-0.0.41-03 implements this rule, the reaping agent's ledger entry MUST include: `"Reaped lock for OBPI-<id> (agent: <A>, TTL exceeded at <timestamp>); created abandoned_by_reaper register entry at <path> before release."` The register entry path is proof the handoff was created; the ledger entry is the agent's attestation that it was created before the reap.

**The predicate is default-DENY (GHI #763).** `is_exchange_register_entry` admits a document only when it carries the shape an exchange writer actually emits — `mode: CREATE` and not `abandoned` — so `CHECKPOINT`, `RESUME`, and any mode invented later are refused without being enumerated. This inverts the earlier blocklist, which admitted by default and subtracted known-bad shapes one reactive commit at a time (`abandoned`, then `CHECKPOINT` under GHI #756); each exclusion could only be written *after* the harm it prevented. Location is the first fence — session documents no longer enter `.gzkit/locks/exchange/` at all — and this predicate is the second. `gz validate --lock-exchange-coupling` remains the ledger-replay backstop for a release whose `handoff_path` was resolved by any other route, and for historical events still citing `.gzkit/handoffs/`.

**Anti-pattern:** placing content in the section it fits rather than the section it belongs to. The implementation summary is retrospective and filing it under `## Pending Work / Open Loops` — as the writer did for all 33 records before GHI #764 — describes finished work as pending. A section that emits byte-identical text across every record is not a low-value section; it is a section with no channel.


Lifted 2026-08-29 at version `0.6.0` (rule now at `0.7.0`).

> **Rule version:** `0.6.0` — GHI #764: adds § Binding Sub-Invariant 7 (the exchange record carries an observation report). The record is two things by operator canon — the fact of block vacation AND an observation report of what happened during possession — and only the first half was implemented: the completion writer had three content inlets for seven sections, so four sections emitted boilerplate byte-identical across all 33 records on disk, and those four are the observation report's own subject matter. The implementation summary was also filed under `## Pending Work / Open Loops`, a prospective heading for retrospective content. Inlets are OPTIONAL and sourced from the brief, so GHI #619's input-free floor is unchanged. Prior `0.5.0` — GHI #763: the token block's register entry is an **exchange record**, named and stored as one. It lived in `.gzkit/handoffs/` under session-handoff identifiers, so system membership had to be *inferred* from a shared word, path, and directory rather than read from a discriminator — and was inferred wrongly twice in one session. Records now live in `.gzkit/locks/exchange/` (location types membership), the writers/finder are `exchange`-named in `gzkit.exchange_records`, and `--lock-handoff-coupling` survives as a deprecated alias of `--lock-exchange-coupling`. § Sub-Invariant 5's predicate is now **default-deny**: it admits only the shape an exchange writer emits, so a document kind nobody admitted is refused without having to be enumerated first. The ledger payload key `handoff_path` is FROZEN on the wire — 204 append-only events carry it. Prior `0.4.0` — GHI #756: § Binding Sub-Invariant 5 now names `mode: CHECKPOINT` as a third disqualifier alongside `abandoned: true`. `mode` was `Literal["CREATE", "RESUME"]` and `find_exchange_for_release` never read it, so once the mid-flight bookmark mode existed, a bookmark postdating the claim would have satisfied the release precondition — a token surrendered on the evidence of a session that never departed. The predicate now skips checkpoints at the live gate and `gz validate --lock-exchange-coupling` backstops it on ledger replay. Prior `0.3.1` — diet pass (operator ruling 2026-08-02): lifted § Vocabulary, § Cross-Links, and § Audit Path to `docs/governance/token-block-doctrine.md` (correcting the retired "5:1 governance ratio" citation in transit); binding sub-invariants unchanged. Prior `0.3.0` — added § Binding Sub-Invariant 6 (completion surrender is mechanical): `gz obpi complete` (and the `gz obpi pipeline` sync stage that invokes it) writes the register-entry handoff and releases any held lock automatically (GHI #619), so the token's exit edge no longer requires an operator-authored handoff or a manual `gz obpi lock release`. This does NOT relax Sub-Invariant 5 — completion produces the register entry mechanically rather than demanding the operator author one; the fail-closed manual release path is unchanged for mid-traversal surrender. Prior `0.2.0` — Sub-Invariant 2 minimum-information channels are now named per-field: items 1/2/4 are frontmatter keys, item 3 is the `## Decisions Made` body section. Resolves the rule↔validator↔producer drift where the prose said "frontmatter or body" but both `gz validate --lock-exchange-coupling` and the machine-generated reaping handoff already use frontmatter. Prior `0.1.1` — trimmed railway-history pedagogy while preserving all lock-release and handoff invariants.

### Lifted 2026-10-17 at version `0.9.0` (rule now at `0.9.1`)

The version banner as it stood, lifted verbatim to keep the per-turn banner to its one-sentence rationale (drydock RO-1 act d):

> **Rule version:** `0.9.0` — carries the operator's three-subjects ruling verbatim, so the transit/exchange/handoff fence and the airlock's purposes load where lock and exchange work happens (GHI #1091, sweep finding S08). Prior `0.8.0` lifted to [Rule Version History](rule-version-history.md#token-block-disciplinemd). Binding rules unchanged apart from the carried ruling.

## `tool-skill-runbook-alignment.md`

Prior `0.5.3` banner: *"version narrative lifted to Rule Version History; binding rules unchanged."* Superseded 2026-11-08 by `0.5.4` (operator, *"fix what is stale"*): § Enforcement posture called Invariant 1 mechanical and `gz validate --cli-alignment` fail-closed and "the honest witness"; both scopes are explicit-only and listed in `data/validator_reachability_grandfather.json` as reachable from no gate. The scan is also described as covering multi-word verb paths (GHI #588), not top-level verbs only.

### Lifted 2026-09-17 at version `0.5.0` (rule now at `0.5.1`)

Patch: the pointer to `governance-core.md` § Operator-doc verb resolution now names `AGENTS.md` § Governance doctrine surfaces, the clause's home since the rule was folded into the root contract (GHI #921). No other change.

Lifted 2026-08-29 at version `0.4.0` (rule now at `0.5.0`).

> **Rule version:** `0.4.0` — § When to apply — *Authoring a new CLI verb* now names the wielding skill as **one of seven** obligations and points at `.gzkit/rules/cli.md` § Adding CLI Features — New Subcommand as the authority, instead of reading as the whole requirement. Measured 2026-08-22: the new-verb obligation set was described in three places and no two agreed — this row named 1 obligation, `cli.md` § Consistency named 3, and `cli.md` § New Subcommand named 4, against 7 that fail closed. An author who found this row first shipped a skill and nothing else. This is GHI #787's class recurring on a second surface: a point-of-use coupling checklist that undercounts its own obligations, discovered by the slowest gate rather than the cheapest. One authority, others point at it. Prior `0.3.0` — Movement C family closure, rules arm: adds § Enforcement posture, which states in the rule's own text that Invariant 1 is mechanical while Invariants 2 and 3 are advisory by design. The scorecard carried rows 29 and 30 as **Promotable** for months on the premise that the skill→runbook cross-reference and output-form fixtures were merely unbuilt. They are not merely unbuilt: both invariants turn on *"the same operator moment"*, and no repository surface represents an operator moment as a comparable object — the runbook prescribes verbs in prose, so a checker would have to score the agreement of two prose surfaces, which is grading by shape. The section also names the mechanical witness that DOES exist nearby (`gz validate --cli-alignment`, which catches the renamed-verb half of Invariant 2) so the advisory scope is the residue, not the whole. Re-scored `Judgment` at `docs/governance/advisory-rules-audit.md` rows 29 and 30; re-scoring without this text edit would have been laundering (operator ruling 2026-08-08). Prior `0.2.0` — lifted pedagogy, canonical violations, and enforcement details to rationale doc under GHI #327.

### Lifted 2026-10-17 at version `0.5.2` (rule now at `0.5.3`)

The version banner as it stood, lifted verbatim to keep the per-turn banner to its one-sentence rationale (drydock RO-1 act d):

> **Rule version:** `0.5.2` — remove the follow-up-issue alternative that contradicted the governing same-patch skill obligation (GHI #1043). Prior history: [Rule Version History](rule-version-history.md#tool-skill-runbook-alignmentmd).

## `brief-heading-conventions.md`

Lifted 2026-08-30 at version `0.1.0` (rule now at `0.2.0`).

> **Rule version:** `0.1.0` — adds the body-level version marker required by
> `skill-surface-sync.md` § Non-negotiable rules #2, which this file never
> carried (Pass A run 2026-07-16 marker sweep). Content unchanged; no conflict
> row was raised against this rule.

### Lifted 2026-10-17 at version `0.2.0` (rule now at `0.2.1`)

The version banner as it stood, lifted verbatim to keep the per-turn banner to its one-sentence rationale (drydock RO-1 act d):

> **Rule version:** `0.2.0` — scored for real under GHI #921 (2026-08-30). This rule sat in `data/advisory_scorecard_grandfather.json`, pinned at `0.1.0` against a version nobody recorded; the pin is stripped by any edit, so its clauses were re-read and its Coverage Ledger rows added or corrected in the same commit. Prior version history lifted to [Rule Version History](rule-version-history.md#brief-heading-conventionsmd). Binding rules unchanged.

### Lifted 2026-11-27 at version `0.2.1` (rule now at `0.2.2`)

The version banner as it stood, lifted with its link rebased to this page (GHI #1414):

> **Rule version:** `0.2.1` — version narrative lifted to [Rule Version History](rule-version-history.md#brief-heading-conventionsmd); binding rules unchanged.

## `changelog-release-notes.md`

Lifted 2026-08-30 at version `1.1.0` (rule now at `1.2.0`).

> **Rule version:** `1.1.0` — the hermetic `gz validate --changelog` structural scope landed; corrected the release-notes enforcement wording (no mechanical release-notes validator exists) (GHI #685).

### Lifted 2026-10-17 at version `1.2.1` (rule now at `1.2.2`)

The version banner as it stood, lifted verbatim to keep the per-turn banner to its one-sentence rationale (drydock RO-1 act d):

> **Rule version:** `1.2.1` — distinguish operator release approval from OBPI/ADR Gate 5 completion (GHI #1041), preserving release review and provenance. Prior history: [Rule Version History](rule-version-history.md#changelog-release-notesmd).

## `complexity-doctrine.md`

### Changed 2026-11-13 at version `0.4.3` (RP-7 held ruling H7)

Prior `0.4.2` banner, verbatim: *"the canonical-string example cites the binding 2026-10-22 distillation at `§ lizard-ccn`, not retired Radon's `radon-cc` (operator, 2026-11-08: *"fix what is stale"*)"*. Superseded on the operator's *"A: Fix and loosen"*: the pairing example *"(e.g. p90 = 7)"* was retired Radon's `radon_cc` figure; it now cites Lizard's `lizard_ccn` p90 of 8 from the binding 2026-10-22 distillation. `tests/complexity/test_citation.py` pinned the literal 7 beyond what REQ-0.0.27-05-02 requires (*"both forms are required for every cited boundary"*); it now asserts a percentile paired with its absolute value, repaired at the surface under the attested-REQ rule.

Prior `0.4.1` banner: *"version narrative lifted to Rule Version History; binding rules unchanged."* Superseded 2026-11-08 by `0.4.2` (operator: *"fix what is stale"*): the canonical-string example cites the binding 2026-10-22 distillation at `§ lizard-ccn`, where it cited the retired metric at *"distilled-characteristics-2026-05-04.md § radon-cc (corpus revision 1)"* (Radon retired in RO-9 tranche 4, GHI #1183). The pairing example *"(e.g. p90 = 7)"*, also `radon_cc`'s, was left for an operator ruling because an attested test pins it.

Lifted 2026-08-30 at version `0.3.1` (rule now at `0.4.0`).

> **Rule version:** `0.3.1` — renamed prohibited `## Corpus Anti-Patterns` heading → `## Corpus Disqualifiers` (OBPI-0.0.54-04 shape conformance pass).

### Lifted 2026-10-17 at version `0.4.0` (rule now at `0.4.1`)

The version banner as it stood, lifted verbatim to keep the per-turn banner to its one-sentence rationale (drydock RO-1 act d):

> **Rule version:** `0.4.0` — scored for real under GHI #921 (2026-08-30). This rule sat in `data/advisory_scorecard_grandfather.json`, pinned at `0.3.1` against a version nobody recorded; the pin is stripped by any edit, so its clauses were re-read and its Coverage Ledger rows added or corrected in the same commit. Prior version history lifted to [Rule Version History](rule-version-history.md#complexity-doctrinemd). Binding rules unchanged.

## `complexity-thresholds.md`

Prior `0.6.0` banner: *"the table binds to the 2026-10-22 distillation: Radon's seven metrics retire, module size is `lizard_file_nloc`, and nesting depth leaves the bootstrap carve-out for corpus bands (RO-9 tranche 4, GHI #1183)."* Superseded 2026-11-08 by `0.6.1` (operator: *"fix what is stale"*): the `block` row read *"`gz complexity advise` exits 3 and the auto-chain hook refuses the commit"*, though the hook is opt-in and not installed here; and the amendment protocol read *"**Silent edits are forbidden** by the validator"*, though `gz validate --complexity-thresholds` checks no edit's provenance. § Invariant's one-authority claim was left for an operator ruling.

Lifted 2026-08-30 at version `0.4.0` (rule now at `0.5.0`).

> **Rule version:** `0.4.0` — GHI #469: corrected `> See [...]` pointer paths from file-relative `../../docs/...` to repo-root-relative `docs/...` so `gz validate --pointer-anchors` resolves them correctly (ADR-0.0.33 Invariant 3).

### Lifted 2026-10-17 at version `0.5.0` (rule now at `0.5.1`)

The version banner as it stood, lifted verbatim to keep the per-turn banner to its one-sentence rationale (drydock RO-1 act d):

> **Rule version:** `0.5.0` — scored for real under GHI #921 (2026-08-30). This rule sat in `data/advisory_scorecard_grandfather.json`, pinned at `0.4.0` against a version nobody recorded; the pin is stripped by any edit, so its clauses were re-read and its Coverage Ledger rows added or corrected in the same commit. Prior version history lifted to [Rule Version History](rule-version-history.md#complexity-thresholdsmd). Binding rules unchanged.

### Lifted 2026-10-22 at version `0.5.1` (rule now at `0.5.2`)

> **Rule version:** `0.5.1` — version narrative lifted to [Rule Version History](rule-version-history.md#complexity-thresholdsmd); binding rules unchanged.

### Lifted 2026-10-22 at version `0.5.2` (rule now at `0.6.0`)

> **Rule version:** `0.5.2` — xenon is no longer named as a consumer of the table: it never read the table, and RO-9 tranche 4 retired it (GHI #1183); prior banners in [Rule Version History](rule-version-history.md#complexity-thresholdsmd). Binding rules unchanged.

## `models.md`

### Changed 2026-11-12 at version `0.3.0` (R&D run hexagonal-specification, disposition row 4)

Prior `0.2.2` banner, verbatim: *"§ Verify names the deliberate `extra="allow"` models that mirror an open schema, under the operator's "fix what is stale" (2026-11-08)."* Superseded on the operator's *"closed-set rule"*: § Closed sets adds the run's ruling that widening a schema `enum`, `StrEnum` or `Literal` needs a recorded ruling, never a widen-to-pass, with old values tolerated on reading only; the rule's paths gain `src/gzkit/schemas/**`, so it loads where the widening happens. Scorecard row 27b added.

Prior `0.2.1` banner: *"version narrative lifted to Rule Version History; binding rules unchanged."* Superseded 2026-11-08 by `0.2.2` under the operator's *"fix what is stale"*: § Verify required `extra="forbid"` on every model while eight deliberately use `extra="allow"` to mirror an open schema (the `gzkit.core.models` frontmatter models, `ConceptFrontmatter` per ADR-0.30.0, `ObpiReceiptEvidence`).

Lifted 2026-08-30 at version `0.1.0` (rule now at `0.2.0`).

> **Rule version:** `0.1.0` — initial shape conformance pass; renamed prohibited heading (OBPI-0.0.54-04).

### Lifted 2026-10-17 at version `0.2.0` (rule now at `0.2.1`)

The version banner as it stood, lifted verbatim to keep the per-turn banner to its one-sentence rationale (drydock RO-1 act d):

> **Rule version:** `0.2.0` — scored for real under GHI #921 (2026-08-30). This rule sat in `data/advisory_scorecard_grandfather.json`, pinned at `0.1.0` against a version nobody recorded; the pin is stripped by any edit, so its clauses were re-read and its Coverage Ledger rows added or corrected in the same commit. Prior version history lifted to [Rule Version History](rule-version-history.md#modelsmd). Binding rules unchanged.

## `weaponeering.md`

### Created 2026-10-10 at version `0.1.0` (R&D run `renewing-vows`, row 4 part 5; landed on *"land it"*)

First edition. Six operative claims from the operator's ruling of 2026-10-05 (*"A with
evidence-cited subtraction and free addition"*); advisory until the runtime check lands with
the sortie layer proposed after `ADR-0.35.0` briefs 15 to 20. No prior marker.

### Lifted 2026-10-17 at version `0.1.0` (rule now at `0.1.1`)

The version banner as it stood, lifted verbatim to keep the per-turn banner to its one-sentence rationale (drydock RO-1 act d):

> **Rule version:** `0.1.0` — first edition, from R&D run `renewing-vows` (operator ruling 2026-10-05, verbatim: *"A with evidence-cited subtraction and free addition"*; landed on the operator's *"land it"* under the go on row 4, 2026-10-10). **Advisory until its witness lands**: the runtime check is part of the sortie layer proposed after `ADR-0.35.0` briefs 15 to 20. Until then the planner reads this rule and the completion gate does not; a sortie set that departs from it is a finding for the operator, not a refusal.

## `skill-authoring.md`

### Lifted 2026-10-17 at version `0.2.0` (rule now at `0.2.1`)

The version banner as it stood, lifted verbatim to keep the per-turn banner to its one-sentence rationale (drydock RO-1 act d):

> **Rule version:** `0.2.0` — clause 6 carries the compress-before-lift order (operator ruling 2026-09-20, *"if we hit a limit then the agent htting the limit needs to stop and look for opportunities for compression and merging. We can't just have these grow, we need a discipline."*). `0.1.1` — the declared standard for skill bodies (operator ruling 2026-09-19, *"its both an authoring AND chore scope"*); until now the only statement of it lived inside the `skill-authoring-quality` chore.
