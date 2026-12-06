# The conceptual-model run: the account for review

> A view over [`../conceptual-model.md`](../conceptual-model.md), written 2026-12-06 for the
> operator to read before sign-off. It holds no authority: where it and the record differ, the
> record governs.

## The problem

The drydock taxonomy walk stopped at W51 (2026-11-24). The agent kept offering A/B/C options on
concepts it had not separated, and each option carried the confusion forward. Operator: *"you keep
offering easy solutions, but we are learning that there is a signifocant amount of conflation
here"*.

The walk had sampled thirteen of these conflations: one term or one record carrying two or more
concepts. Examples are position and persona; a ruling and the requirement it carries; the
discrepancy, the GHI, the list line and the squawk; identifier and citation.

**The mechanism.** A session coins a local unit, or reuses one, with no designed home. Later work
then builds on it by copying it. The run traced this for *act* and *tranche*, and again for the
numbered page *ruling n*. An agent first wrote a `## Rulings` section on RO-2's page on 2026-10-18.
RO-3 numbered its entries, RO-5 cited one across pages, and code now cites *"RP-12 ruling n"* 885
times. No canon ever defined it. Operator: *"I never designed it with you."*

## The model, as ruled

**What a discrepancy is, and the GHI that records it** (2026-11-25):

- A discrepancy is a finding that gzkit's behavior, process or life-cycle data does not meet its
  declared intent of record. It combines 14 CFR § 43.11(b) and AC 00-71 § 3.1.
- One discrepancy is one failure mechanism, and it is one GHI. The list of discrepancies becomes a
  view over GHIs.
- A GHI's classifications fall into three groups: what it is, where it stands, and how it is ended.
  Each axis has one name and one home:
  - **class:** behavior, process or life-cycle data, as one `class:*` label;
  - **how it surfaced:** one of six values, as one `found:*` label;
  - **lifecycle:** derived from facts, never stored.
- Severity, readiness, route and family are not stored on a GHI. Family is a reading across GHIs,
  kept at a locus. The secondary labels retire, and security sensitivity is read from the diff.
- Native GitHub features come first, using only per-issue ones, because adopters can't add
  organization types.

**`last_reviewed`** (2026-11-25): it records a review, never an edit.

**Construction in the drydock** (2026-11-27, then 2026-12-06):

- RP-12's kit obligations are construction, and the drydock may legitimately build them: *"classic
  dry dock is for repair, refit, rearm, or even upgrade"*.
- A package and an order are each one kind. Construction goes in work packages of work orders
  binding catalog REQs. Repair goes in repair packages of repair orders and FIXes.
- The return to service package carries both kinds.
- Release follows the input table: construction and remodels ride a minor release, repairs and
  refactors ride patches.

**What a decision is** (2026-12-06):

- A decision is recorded to track the work it decides.
- Decisions come in two kinds: design, and work selection and priority. R&D holds both.
- **Every decision is a typed ledger event.** It carries its kind, the record it decides, whether
  its text is your verbatim words, and what it supersedes. This is the campaign's Movement D box,
  ruled on 2026-08-16 and never built. GHI #838 built `rulings.jsonl` as a stopgap with no tracked
  successor. Operator: *"these should have been going to the ledger"*.
- Every decision already recorded is carried onto the ledger as a new event, marked as carried, with
  a summary never presented as your words. Operator: *"in the spirit of event sourcing"*.
- Later work cites the record (a REQ under `@covers`, an ADR, an order), and the record points at
  its decision.
- No page coins a numbered unit again. Each former sub-id has a record: work goes to orders and
  tasks, findings to GHIs, decisions to events, obligations to REQs or FIXes, and open questions to
  questions put at an order's opening.

**The persona-to-position binding** (2026-12-06): W45's store is corrected. The binding lives in
its own positions record, apart from the glossary.

**Checked and standing:** W9, W44, W46 to W50, and a FIX's source.

## Every name, with its standing

| Name | Standing | Where |
|---|---|---|
| discrepancy | ruled | 2026-11-25, *"A: Declared intent of record"* |
| GHI, as the discrepancy's record | ruled | 2026-11-25, *"A: GHI is its record"* |
| class: behavior, process, life-cycle data | ruled | *"A: Behavior/process/data"* |
| `found:*`, six values | ruled | *"A: Six values, one label"* |
| recorded, classified, resolved, closed | ruled | the B12 states; derived, *"A: Derived, not stored"* |
| failure mechanism | sourced, then ruled | `ghi-close` step 7b's own term; *"Two concepts (Recommended)"* |
| family | ruled | a reading across GHIs, *"Not stored (Recommended)"* |
| readiness | settled by canon | `ghi-batch-closure` Q5 |
| urgency | sourced | `ghi-triage`'s per-run grade (*blocking, degrading, latent*) |
| hold on return to service | ruled | *"yes, record that and move to readiness"* |
| severity, as a stored axis | retired | no reader |
| decision | ruled | *"these should have been going to the ledger"* |
| design / work selection and priority | ruled | the operator's own words |
| carried decision | ruled | *"b seems most prudent"* |
| the decision event's name | sourced, not ruled | Movement D names `ruling_issued` and `ruling_superseded`; this run says *decision event*; the work package proposes the name and the operator rules it, with how a *ruling* relates to a *decision* (ruled at review, 2026-12-06) |
| *ruling n*, numbered on a page | contradicted | agent-coined, defined by no canon; retired as a unit |
| work package / repair package; work order / repair order | ruled | W29, W30, W46 |
| positions record | ruled as a record; its file name unsourced | `data/positions.json` was offered as an example only |
| dispatch report | ruled | W48 |

## What each row would produce

1. **Records, proposed only.**
   - Movement D's work package: the decision events, the verb, the views, and the carry of every
     decision already recorded.
   - The split of each drydock package that holds construction.
   - RP-12 O8 revised to build the positions record.
   - RP-12's list of discrepancies made a view over GHIs.

   You admit and initiate each one, or not.
2. **GHIs.** Already done in the run: the prompt audit's 51 mechanisms were walked one at a time,
   each filed as its own GHI as the walk reached it, save M35 and M47 (carried by W35 and by
   diamond 2) and M49 (no defect). Three stay open: #1357, #1409 and #1412. #1398 was withdrawn.
3. **Chore.** Not pursued. The re-armed staleness audit is the witness.
4. **Canon surfaces, drafted on your go.**
   - The GHI's classification across `ghi-author`, `ghi-close`, `ghi-triage` and the `gh` rule.
   - The failure mechanism and family wording.
   - `skill-surface-sync` rule 6 and its scorecard row 33c.
   - Requirements model § 12.
   - The Movement D box.
   - Defect-fix routing's OBPI arm.
   - W45's wording.
5. **Program.** Repoint the 885 *"ruling n"* citations in code to the records they rely on, as each
   record is admitted.
6. **No action.** Severity, readiness, route, family and issue types, each with its reason and its
   revisit condition.
7. **Further research.** The documentation R&D of W15 is named. W15 opens it after the walk, inside
   the drydock; the seal forbids it before exit. That contradiction is put at the row's go.

Rows 4 and 5 are placed in no drydock order, so ruling C reads them as GHIs unless you place them;
that is put at each row's go (ruled at review, 2026-12-06).

## What signing off does and does not do

Funding the run closes diamond 1. No row is executed by the sign-off: each row moves only on your go
for that row. The taxonomy walk then resumes at T31 to T36 and T39 (finding 5's order of work).
