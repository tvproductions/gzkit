# Commands

All command surfaces use `gz [subcommand] [*] [*]`.

Command reference pages are operator manpages and part of Gate 3 proof.

---

## Governance

| Command | Description |
|---------|-------------|
| [`gz init`](init.md) | Initialize gzkit in a repository |
| [`gz upgrade`](upgrade.md) | Surface-only refresh of `.gzkit/<surface>/` from the installed wheel |
| [`gz prd`](prd.md) | Create a Product Requirements Document |
| [`gz constitute`](constitute.md) | Create a constitution artifact |
| [`gz specify`](specify.md) | Create an implementation brief (including OBPIs) |
| [`gz plan create`](plan-create.md) | Create an ADR |
| [`gz plan audit`](plan-audit.md) | Structural prerequisite check for plan-OBPI alignment |
| [`gz justify`](justify.md) | Produce a pre-execution reasoning scaffold (8 sections) |
| [`gz knowledge`](knowledge.md) | Generate/refresh OKF knowledge bundle |
| [`gz knowledge generate`](knowledge-generate.md) | Emit the OKF knowledge bundle |
| [`gz knowledge refresh`](knowledge-refresh.md) | Re-generate the bundle idempotently from current sources |
| [`gz context`](context.md) | Render focused-context Markdown payload (ADR + OBPIs + covering tests + governance) for one ADR |
| [`gz implement`](implement.md) | Run Gate 2 and record results |
| [`gz gates`](gates.md) | Run lane-required gates |
| [`gz status`](status.md) | Show multi-ADR OBPI progress and lifecycle status |
| [`gz state`](state.md) | Show artifact graph and readiness filters |
| [`gz adr status`](adr-status.md) | Show focused OBPI progress for one ADR |
| [`gz adr report`](adr-report.md) | Deterministic tabular report (summary or single ADR) |
| [`gz adr promote`](adr-promote.md) | Promote a pool ADR into canonical ADR package structure |
| [`gz adr demote`](adr-demote.md) | Demote a feature/foundation ADR back to pool (inverse of promote) |
| [`gz adr evaluate`](adr-evaluate.md) | Evaluate ADR/OBPI quality (deterministic scoring with verdict) |
| [`gz adr audit-check`](adr-audit-check.md) | Verify OBPI completeness/evidence for one ADR |
| [`gz adr fidelity`](adr-fidelity.md) | Run ADR Fidelity Assertions against the running system |
| [`gz adr covers-check`](adr-covers-check.md) | Verify ADR/OBPI @covers traceability in tests |
| [`gz adr new`](adr-new.md) | Write a proposed classic ADR, one architecture decision, as its first edition under `docs/design/decisions/` (requirements model § 13.1) |
| [`gz adr revise`](adr-revise.md) | Write a classic ADR's next edition for an editorial change; a different choice is a new ADR |
| [`gz adr approve`](adr-approve.md) | Book the operator's approval of one committed edition, making the decision Current, booked before the frontmatter; `--resume` writes it |
| [`gz adr retire`](adr-retire.md) | Book a classic ADR's retirement with its reason and replacement, booked before the frontmatter; `--resume` writes it |
| [`gz adr show`](adr-show.md) | Show a classic ADR's state from the ledger, its editions and the ASRs whose `decided_by` names it |
| [`gz flags`](flags.md) | Display all registered feature flags with current values |
| [`gz flag explain`](flag-explain.md) | Inspect one flag: metadata, resolved value, staleness, linked ADR |
| [`gz closeout`](closeout.md) | Present closeout paths/commands and record closeout initiation |
| [`gz patch release`](patch-release.md) | Run the GHI-driven patch release ceremony |
| [`gz attest`](attest.md) | Record human attestation with prerequisite enforcement |
| [`gz audit`](audit.md) | Run strict post-attestation audit reconciliation |
| [`gz adr emit-receipt`](adr-emit-receipt.md) | Emit completed/validated receipt with optional evidence scope |
| [`gz obpi status`](obpi-status.md) | Show focused runtime status for one OBPI |
| [`gz obpi acceptance`](obpi-acceptance.md) | Execute obligation proof and retain independent review closure |
| [`gz obpi adversary-workspace`](obpi-adversary-workspace.md) | Materialize the Step-4b adversary's disposable writable checkout |
| [`gz obpi present-evidence`](obpi-present-evidence.md) | Generate Step-4a proof input and report pending independent closure |
| [`gz obpi pipeline`](obpi-pipeline.md) | Launch the OBPI pipeline runtime surface |
| [`gz obpi dispatch`](obpi-dispatch.md) | Record a Stage-2 subagent dispatch, or declare a single-driver run |
| [`gz obpi validate`](obpi-validate.md) | Validate OBPI brief(s) for authored, scaffold, and completion readiness |
| [`gz obpi sync`](obpi-sync.md) | Fail-closed reconciliation for one OBPI (receipt + ADR table) |
| [`gz obpi brief-drift`](obpi-brief-drift.md) | Check an OBPI brief against project state across five drift dimensions |
| [`gz obpi emit-receipt`](obpi-emit-receipt.md) | Emit completed/validated receipt for one OBPI |
| [`gz obpi repudiate`](obpi-repudiate.md) | Repudiate a fraudulent or erroneous OBPI completion without retiring the OBPI |
| [`gz obpi supersede`](obpi-supersede.md) | Supersede one OBPI by another |
| [`gz obpi block`](obpi-block.md) | Record that an OBPI is waiting on an operator ruling |
| [`gz obpi unblock`](obpi-unblock.md) | Record the operator ruling that releases a blocked OBPI |
| [`gz obpi withdraw`](obpi-withdraw.md) | Record an OBPI withdrawal event |
| [`gz obpi lock claim`](obpi-lock-claim.md) | Claim an OBPI work lock |
| [`gz obpi lock release`](obpi-lock-release.md) | Release an OBPI work lock |
| [`gz obpi lock check`](obpi-lock-check.md) | Check if an OBPI is locked |
| [`gz obpi lock list`](obpi-lock-list.md) | List active OBPI work locks |
| [`gz obpi audit`](obpi-audit.md) | Gather evidence for OBPI brief and record in audit ledger |
| [`gz obpi complete`](obpi-complete.md) | Atomically complete an OBPI (validate, write evidence, emit receipt) |
| [`gz git-sync`](git-sync.md) | Run guarded sync ritual |
| [`gz ledger correct`](ledger-correct.md) | Append a corrective action against a prior ledger row |
| [`gz ledger corrections`](ledger-corrections.md) | List every ledger row currently under a correction |
| [`gz ledger merge-driver`](ledger-merge-driver.md) | Reconcile a conflicted append-only JSONL file (invoked by git) |
| [`gz chores list`](chores-list.md) | List declared chores from the config registry |
| [`gz chores plan`](chores-plan.md) | Show deterministic plan details for one chore |
| [`gz chores run`](chores-run.md) | Execute one chore and append a dated log |
| [`gz chores status`](chores-status.md) | Report every chore's staleness band without running it; announces, never gates |
| [`gz chores audit`](chores-audit.md) | Audit chore log presence for one/all chores |
| [`gz chores doctor`](chores-doctor.md) | Re-scaffold missing or damaged canonical chores; preserve `proofs/` |
| [`gz chores propose-ghi`](chores-propose-ghi.md) | File GitHub issues for unfiled cluster proposal records in a chore's `proofs/` |
| [`gz chores record-processed`](chores-record-processed.md) | Book a tautological-test op the decommission chore processed |
| [`gz migrate-semver`](migrate-semver.md) | Record SemVer ID rename events |
| [`gz mx enter`](mx-enter.md) | Open the Maintenance Hangar (MX) mode |
| [`gz mx exit`](mx-exit.md) | Close the Maintenance Hangar — hard gate (re-run every guard at full strength) |
| [`gz mx renew`](mx-renew.md) | Renew the open session's lease; runs no guard |
| [`gz mx repair`](mx-repair.md) | Repair an unreadable, missing or unbound marker |
| [`gz mx rts new`](mx-rts-new.md) | Write a new return to service package with the next `RTS-nnnn-<slug>` |
| [`gz mx rts carry`](mx-rts-carry.md) | Add packages to a return to service package, add-only |
| [`gz mx rts bind`](mx-rts-bind.md) | Bind the open session to its return to service package, once |
| [`gz permitted-entry`](permitted-entry.md) | Airlock permitted-entry door — ad-hoc reconnaissance, light repair at most |
| [`gz register-adrs`](register-adrs.md) | Register existing ADR packages and linked OBPIs into ledger |
| [`gz personas drift`](personas-drift.md) | Report persona trait adherence from behavioral proxies |
| [`gz personas list`](personas-list.md) | Enumerate persona files from `.gzkit/personas/` |
| [`gz ontology sense`](ontology-sense.md) | Sweep the current structural shape and surface STRUCTURAL seams |
| [`gz ontology trace`](ontology-trace.md) | Walk one node's vertical lineage + lateral proof with edge provenance |
| [`gz ontology resense`](ontology-resense.md) | Diff the current shape versus the last sweep (the airlock re-sense gate) |
| [`gz ontology seams`](ontology-seams.md) | Fast contacts-only STRUCTURAL seam check |
| [`gz ontology reach`](ontology-reach.md) | Return one node's downstream blast-radius (transitive dependents) |
| [`gz airlock in`](airlock-in.md) | Run the airlock-IN preflight membrane for a target OBPI (diagnostic-only) |
| [`gz airlock out`](airlock-out.md) | Run the airlock-OUT exit drift-diff for a target OBPI (diagnostic-only) |
| [`gz handoff list`](handoff-list.md) | List session handoffs newest-first, optionally scoped by ADR |
| [`gz handoff resume`](handoff-resume.md) | Report the newest handoff for an ADR, its staleness, and first next step |
| [`gz handoff create`](handoff-create.md) | Author a handoff, fail-closed through the validation gate |
| [`gz handoff rulings`](handoff-rulings.md) | Read the append-only settled-ruling corpus carried across sessions |
| [`gz handoff decide`](handoff-decide.md) | Book the operator's transit decision on a resumed handoff (advisory record; it gates nothing) |
| [`gz canary review`](canary-review.md) | Record the operator's review of guard mutation canaries as ledger witnesses |
| [`gz wp new`](wp-new.md) | Write a new work-package record with the next id in the one series (drydock RO-5) |
| [`gz wp attach`](wp-attach.md) | Attach GitHub issues to a repair package |
| [`gz wp resolve`](wp-resolve.md) | Record an issue's close against its repair package |
| [`gz wp evidence`](wp-evidence.md) | Append objective quality evidence to a live work package |
| [`gz wp initiate`](wp-initiate.md) | Initiate a work package on the operator's words |
| [`gz wp freeze`](wp-freeze.md) | Freeze a work package's REQ baseline after the nine-criteria review |
| [`gz wp commence`](wp-commence.md) | Record that work has commenced on a frozen work package |
| [`gz wp accept`](wp-accept.md) | Record a commenced work package's own final inspection (C10) |
| [`gz wp close`](wp-close.md) | Close an accepted work package through Gate 5 |
| [`gz wp change`](wp-change.md) | Record one change on the change ladder, or an alteration or departure |
| [`gz wp dispatch`](wp-dispatch.md) | Record a dispatch on a commenced package, holding the fix-cycle bound |
| [`gz wp inspect`](wp-inspect.md) | Mint a QAI dispatch against an owed (I) point and print its brief |
| [`gz wp acceptance`](wp-acceptance.md) | Execute proof, record independent reviews and derive readiness on a work package |
| [`gz wp block`](wp-block.md) | Book a stop: a package or order awaits its resolver |
| [`gz wp unblock`](wp-unblock.md) | Record a stop's resolution, or the operator's lift of it |
| [`gz wp show`](wp-show.md) | Show a work package's record, state and ledger history |
| [`gz wp withdraw-legacy`](wp-withdraw-legacy.md) | Withdraw a legacy unit, permanently, on a human witness |
| [`gz wp runs`](wp-runs.md) | Report what the ledger says every run in flight has reached |
| [`gz wp order new`](wp-order-new.md) | Write a new order's record with the next `RO-/WO-nnnn-<slug>` (RP-12 O2) |
| [`gz wp order freeze`](wp-order-freeze.md) | Freeze an order's REQ baseline and seal its package's footprint (RP-12 O2) |
| [`gz wp order commence`](wp-order-commence.md) | Record that work has commenced on a frozen order (RP-12 O2) |
| [`gz wp order accept`](wp-order-accept.md) | Accept a commenced order once its own acceptance reads ready (RP-12 O2) |
| [`gz wp order close`](wp-order-close.md) | Close an order through Gate 5 with the operator's words (RP-12 O2) |
| [`gz wp order show`](wp-order-show.md) | Show an order's record, its package's kind, its state and its baseline |
| [`gz wp tag issue`](wp-tag-issue.md) | Issue a tag on an opened or frozen order, as the coordinator (RP-12 O3) |
| [`gz wp tag show`](wp-tag-show.md) | Show the tag-out log: the open tags, or every tag with `--all` (RP-12 O3) |
| [`gz wp tag hang`](wp-tag-hang.md) | Hang an issued tag, as the Repair dispatch's stamped call (RP-12 O3) |
| [`gz wp tag authorize`](wp-tag-authorize.md) | Authorize a hung tag's clearance, as the coordinator (RP-12 O3) |
| [`gz wp tag clear`](wp-tag-clear.md) | Clear an authorized tag, as the Restoration dispatch's stamped call (RP-12 O3) |
| [`gz wp discrepancy clear`](wp-discrepancy-clear.md) | Clear a line on the list of discrepancies on its evidence, the coordinator's call (RP-12 O4) |
| [`gz wp discrepancy record`](wp-discrepancy-record.md) | Record a line on the list of discrepancies, the coordinator's or a performer's find (RP-12 O4) |
| [`gz wp discrepancy show`](wp-discrepancy-show.md) | Show the list of discrepancies: the open lines, or every line with `--all` (RP-12 O4) |
| [`gz wp entry book`](wp-entry-book.md) | Book a maintenance-record entry, as the stamped call of the dispatch that did the work (RP-12 O4) |
| [`gz wp entry show`](wp-entry-show.md) | Show the maintenance record: every entry, with its order's Gate 5 (RP-12 O4) |
| [`gz wp req new`](wp-req-new.md) | Write a repair requirement with the next `REQ-nnnn-<slug>`, held on its repair package (RP-12 O2) |
| [`gz wp req record-start`](wp-req-record-start.md) | Book an existing repair requirement's start from the commit that holds it (REQ-0024) |
| [`gz wp req accept-start`](wp-req-accept-start.md) | Clear the unverified mark on a repair requirement's start, on the operator's words (REQ-0024) |
| [`gz catalog admit`](catalog-admit.md) | Admit an outcome with its REQs on the operator's word, booked before the store; `--resume` finishes one (RP-11 ruling 1) |
| [`gz catalog approve`](catalog-approve.md) | Book the operator's approval of an outcome's committed specification with its REQ set, booked before the field; `--resume` writes it (requirements model § 13.6) |
| [`gz catalog capability`](catalog-capability.md) | Write a capability to the requirements catalog, its code the family's next (RP-11 ruling 7) |
| [`gz catalog edit`](catalog-edit.md) | Edit one field of an admitted outcome or requirement, booked before the store (REQ-0024) |
| [`gz catalog reopen`](catalog-reopen.md) | Return an outcome to designing on the operator's words, unlocking the bound requirements named (REQ-0026) |
| [`gz catalog req`](catalog-req.md) | Admit one catalog REQ into an admitted outcome, booked before the store; `--resume` finishes one (RP-11 Path 1) |
| [`gz catalog transition`](catalog-transition.md) | Move an admitted outcome into designing or a side state, or back to its origin, on the operator's words (RP-11 Path 1) |
| [`gz catalog withdraw`](catalog-withdraw.md) | Withdraw an outcome never released, for good, on the operator's words, once no open package names it; `--resume` finishes a failed store write (REQ-0027) |
| [`gz handoff authorize`](handoff-authorize.md) | Deprecated alias for `gz handoff decide` |
| [`gz handoff archive`](handoff-archive.md) | Move handoffs older than a threshold into `.gzkit/handoffs/archive/` (move-not-delete) |
| [`gz insights remember`](insights-remember.md) | Append one schema-valid record to the insights store and its ledger pointer |
| [`gz insights recurrence`](insights-recurrence.md) | Check whether cited records qualify a failure to become a rule (maxim 13) |
| [`gz roles`](roles.md) | List pipeline agent roles and handoff contracts |
| [`gz task list`](task-list.md) | List tasks for an OBPI with status |
| [`gz task start`](task-start.md) | Start or resume a task |
| [`gz task complete`](task-complete.md) | Complete a task |
| [`gz task block`](task-block.md) | Block a task with reason |
| [`gz task escalate`](task-escalate.md) | Escalate a task with reason |
| [`gz task fanout`](task-fanout.md) | Show TASK fan-out for a REQ-ID |
| [`gz task envelope diagnose`](task-envelope-diagnose.md) | Show per-channel TASK declarations side-by-side for an OBPI |
| [`gz issue file`](issue-file.md) | Cross-repo defect/enhancement filing wrapper (provenance auto-stamp; routes to `tvproductions/gzkit`) |

---

## Validation And Maintenance

| Command | Description |
|---------|-------------|
| [`gz check`](check.md) | Run the per-change quality gate in one pass; `--full` adds the whole unit tier, behave and the full-tier sweeps |
| [`gz drift`](drift.md) | Detect spec-test-code governance drift |
| [`gz lint`](lint.md) | Run code linting checks |
| [`gz format`](format.md) | Auto-format code |
| [`gz smoke`](smoke.md) | Run the smoke/BVT tier against its declared time budget |
| [`gz test`](test.md) | Run unit tests |
| [`gz typecheck`](typecheck.md) | Run static type checks |
| [`gz validate`](validate.md) | Validate governance artifacts |
| [`gz governance render`](governance-render.md) | Render a governance surface (AGENTS.md) from the constitutional invariant registry |
| [`gz complexity distill`](complexity-distill.md) | Run a complexity distillation pass and emit a distilled-characteristics document |
| [`gz complexity advise`](complexity-advise.md) | Run the trigger-time complexity advisor against a file or directory and emit AdvisorDiagnosis output |
| [`gz complexity guide`](complexity-guide.md) | Surface authoring-time complexity hints for functions approaching the warn threshold (advise-band only, never blocks) |
| [`gz skill audit`](skill-audit.md) | Audit skill lifecycle metadata and mirror parity |
| [`gz skill list`](skill-list.md) | List all discovered skills and their metadata |
| [`gz skill new`](skill-new.md) | Create a new skill scaffold |
| [`gz parity check`](parity-check.md) | Run deterministic parity regression checks |
| [`gz readiness audit`](readiness-audit.md) | Audit agent-readiness maturity across core disciplines |
| [`gz readiness evaluate`](readiness-evaluate.md) | Run instruction architecture eval suite with positive/negative controls |
| [`gz check-config-paths`](check-config-paths.md) | Validate configured + manifest path coherence |
| [`gz cli audit`](cli-audit.md) | Validate CLI docs/manpage coverage |
| [`gz agent sync control-surfaces`](agent-sync-control-surfaces.md) | Regenerate control surfaces |
| [`gz covers`](covers.md) | Report requirement coverage from @covers annotations |
| [`gz test-shape`](test-shape.md) | Advisory inventory of test-shape debt (tautological + output assertions) |
| [`gz preflight`](preflight.md) | Detect and clean stale markers and orphan receipts; report expired locks |
| [`gz tidy`](tidy.md) | Report maintenance findings (exit 3 on a breach); `--fix` regenerates control surfaces |
| [`gz interview`](interview.md) | Run interactive governance interviews |
| [`gz chores advise`](chores-advise.md) | Dry-run acceptance criteria for one chore |
| [`gz chores show`](chores-show.md) | Display CHORE.md content for one chore |
| [`gz frontmatter reconcile`](frontmatter-reconcile.md) | Rewrite drifted ADR/OBPI frontmatter to match ledger (ledger-wins) |

---

## ARB (Agent Self-Reporting)

| Command | Description |
|---------|-------------|
| [`gz arb ruff`](arb-ruff.md) | Run ruff via ARB and emit a lint receipt |
| [`gz arb step`](arb-step.md) | Wrap an arbitrary command and emit a step receipt |
| [`gz arb red`](arb-red.md) | Witness a test failing without the code it covers (by REQ or by commit) |
| [`gz arb pair`](arb-pair.md) | Run a code control's red-green pair over one commit (RP-12 ruling 274) |
| [`gz arb ty`](arb-ty.md) | Run the locked ty (`uv run ty`) via ARB step wrapper |
| [`gz arb typecheck`](arb-typecheck.md) | Canonical Heavy-lane type-check receipt — wraps `gz typecheck` scope |
| [`gz arb coverage`](arb-coverage.md) | Run `coverage` via ARB step wrapper |
| [`gz arb validate`](arb-validate.md) | Validate recent receipts against JSON schemas |
| [`gz arb advise`](arb-advise.md) | Summarize recent receipts into recommendations |
| [`gz arb patterns`](arb-patterns.md) | Extract recurring anti-patterns from receipts |
| [`gz arb archive`](arb-archive.md) | Move aged, uncited receipts into `artifacts/receipts/archive/` |

---

## Operator Sequences

Primary daily loop (OBPI-first, pipeline-governed):

1. Orientation and ADR/OBPI context (`gz status`, `gz adr status`, `gz obpi status`)
2. Plan the OBPI, then execute it through `uv run gz obpi pipeline` (wrapper skill `/gz-obpi-pipeline` remains available and defers to the same shared runtime)
3. Present the Heavy-lane acceptance ceremony when required
4. Sync (`gz git-sync --apply`)
5. Emit final OBPI completion accounting from the synced state (`gz obpi emit-receipt`)
6. Reconcile/update brief and ADR state (`gz obpi sync`, `gz adr status`)

ADR closeout loop (after OBPI batch completion):

1. ADR/OBPI reconciliation (`gz adr audit-check`)
2. Spec-test traceability reconciliation (`gz adr covers-check`)
3. Closeout presentation (`gz closeout`)
4. Human attestation (`gz attest`)
5. Post-attestation audit (`gz audit`)
6. ADR-level receipt/accounting (`gz adr emit-receipt`)

---

## Global Options

All commands support:

- `--help`
- `--version`

- [gz report publish](report-publish.md) — retain a big-picture assessment and ledger provenance.
