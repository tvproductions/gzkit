---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-23T07:10:50Z'
agent: claude-code
session_id: 474191a6-0db4-451d-b63e-4995c15dd75c
continues_from: .gzkit/handoffs/20261223T014838Z-addendum-design-basis-approved-rp0005-next.md
---

## The Picture

### Tactical

RP-0005 is initiated. The issue, four repair requirements and repair order for the catalog verbs after entry are drafted in full below and wait for the operator's approval as one package. Nothing is filed, attached, written to the catalog, opened or frozen.

### Operational

RP-0005 stays the front: its withdraw verb is what retires OUT-0001, and the approved addendum outcome is admitted after that. In the way: approval of the drafts, then a change order adding the catalog paths to the package before any freeze. The MX lease is expired; it did not block initiation, and renewing it is a separate decision.

### Strategic

Unchanged: get the replacement taxonomy right and leave the drydock on sound evidence. Last described in 20261223T014838Z-addendum-design-basis-approved-rp0005-next.md.

## Current State Summary

Session `474191a6-0db4-451d-b63e-4995c15dd75c`, continuing from the handoff of 2026-12-23T01:48:38Z.

- `RP-0005-work-packages` was initiated on the operator's words at `2026-12-23T01:50:58.865989+00:00`, committed as `d9c81474a`. The expired MX lease did not block it.
- The three drafts were first returned as summaries in the chat. The Workshop could not find them in the checkout, held approval of them as a bundle, and asked for the full package with three points addressed. It is in § Important Context, in full.
- No requirement, order, issue, outcome or code was changed. The writes are ledger rows, one insight record and this handoff.
- Not run: the unit tier, `gz check`, Behave, the docs build.

**Addendum clarification.** The approved design basis in the preceding handoff stands, with its reconcile clause now ruled: checking the ledger and the worktree before repeating work is the agent's own responsibility, and a question reaches the operator only when that check finds an ambiguity needing their decision. This replaces the preceding handoff's paragraph "Agent's reading of the reconcile clause, not ruled", which would have shown a prompt whenever an addition applied.

## Important Context

### Status of this package

Drafts for the operator's review, complete in this section. Nothing here is filed, attached, written to the catalog, opened or frozen. Ids are not assigned; the slugs are proposals.

### Draft 1: the issue

**Title:** `gz catalog: no verb edits, reopens or withdraws an admitted record`

**Labels:** `defect`, `runtime`. Attaching it to the package later adds `repair` and a comment naming the package.

**Observed.** `uv run gz catalog edit`, `reopen` and `withdraw`, each given `OUT-0001`, are refused the same way: `invalid choice: 'edit' (choose from 'capability', 'admit', 'req', 'transition', 'approve')`. In a throwaway clone, a hand edit to the statement of `REQ-0012-record-direction` in `data/catalog/reqs.json` left `uv run gz validate --catalog` passing. The fix-cycle count is kept per requirement and counter value: `count_fix_cycles` on a requirement at the bound returns 2 for its first counter value and 0 for the next, so raising the counter by hand restarts it. `gz wp unblock --exit reopen` looks for no reopening.

**Expected.** Admitted records can be edited, outcomes reopened and withdrawn, each through a verb, an order's freeze locks what it froze, and a hand edit is caught: `docs/governance/harbor-ro5-work-packages.md` § Amended 2026-10-31, under the change order of 2026-10-30, as later amended by RP-12 rulings 31, 48, 83 and 89.

**Canonical contradiction.** `docs/governance/harbor-pilotage-candidate-2026-10-15.md` lines 3033 and 3048, both open and both blocking return to service.

**Class of failure.** After admission, a catalog record can be changed only by hand, and no check notices the change or what it resets. Introduced by: `unknown`.

**Closure contract.**
- Invariant and authority: an admitted record changes only through a verb that records it; the rulings above.
- Boundary: outcomes, catalog requirements and repair requirements; the edit, reopen and withdraw verbs; order freezes; the fix-cycle count; the `reopen` exit; `gz validate --catalog`.
- Acceptance evidence: the criteria of the four requirements below, by tests on a temporary catalog, valid cases included.
- Exit condition: the four requirements hold and the repair order carrying them closes as proceed.
- Known uncertainties: no tool can tell whether an edit kept the obligation; the named approver and the review judge that. Neighbor: GHI #1451, writers whose checks run outside the write lock.

**Scope hint.** Larger than 100 lines. Surfaces: the footprint in Draft 3. Planned work, not in flight.

**Related.** #1451

### Draft 2: the four repair requirements

All four: kind `BEHAVIOR`, held on `RP-0005-work-packages`, answering the issue above. "Counter" is the field stored as `revision` today and to be renamed `edits` (contract line 3098, outside this order). Evidence is a unit test on a temporary catalog and ledger, in the file named per requirement.

**A. `catalog-edit-recorded`** (evidence: `tests/commands/test_catalog_edit.py`; criterion 6 in `tests/test_work_package_run.py`; criteria 7 and 8 in `tests/governance/test_catalog.py`)

Statement: An admitted outcome, catalog requirement or repair requirement is edited only through `gz catalog edit`, which records the field, the content before and after, who made the edit and who approved it. An edit to a requirement's statement or criteria is an editorial clarification with the obligation unchanged; it raises the counter by one and resets neither proof nor the fix-cycle count. A changed obligation is a new requirement that supersedes the old. A record changed any other way fails `gz validate --catalog`. Rationale: every change to what was promised has a history, and none quietly discards evidence or a bound.

| # | State or input | Required outcome |
|---|---|---|
| 1 | An unlocked record, a field, new content and a named approver | The store holds the new content, and one `catalog_edited` event holds the subject, field, before, after, editor and approver |
| 2 | A clarification of a requirement's statement or criteria | The counter rises by one; a SATISFIED proof still reads SATISFIED; the specification approval in force stays in force |
| 3 | An edit to another editable field: `member_of`, `derives_from`, `applies_to`, `significant` or `decided_by` of a requirement, or a field of an outcome | It is recorded and raises no counter; an edit to an approved outcome's statement makes its approval due for renewal |
| 4 | An edit to a requirement's kind, or to any record's id, or to an outcome's code or capability | Refused, naming the route: a superseding requirement, or withdrawal and a new admission; nothing is written |
| 5 | No approver, unchanged content, or a record the catalog does not hold | Refused; nothing is written |
| 6 | A requirement at the fix-cycle bound whose counter then rises, by the verb or by hand | The next implementing dispatch is still refused; only a superseding requirement starts a clean count |
| 7 | A stored record, a repair requirement included, that differs from its recorded start plus its recorded edits, a hand-raised counter included | `gz validate --catalog` fails, naming the record and the field |
| 8 | A repair requirement written by `gz wp req new`, and the eleven already in the store | Its starting record is on the ledger, so criterion 7 covers it |
| 9 | Two edits, or an edit and an order's freeze, racing on one record | They run under the ledger's one write lock, and the later is checked against what the earlier wrote |

**B. `catalog-freeze-lock`** (evidence: `tests/commands/test_catalog_edit.py`; criterion 6 in `tests/governance/test_catalog.py`)

Statement: From the moment an order freezes a requirement, and after that order closes, no field of the requirement can be edited, and its outcome's statement, modules and user-facing flag cannot be edited. Only a reopening unlocks a catalog requirement or those outcome fields. A repair requirement belongs to no outcome, so it stays locked, and a change to it is a requirement that supersedes it. The lock reads the orders' freezes, since a package holds no baseline of its own. Rationale: work is judged against what was frozen.

| # | State or input | Required outcome |
|---|---|---|
| 1 | An edit to any field of a catalog requirement in an order's frozen baseline, `member_of` included | Refused, naming the order and `gz catalog reopen`; nothing is written |
| 2 | An edit to a repair requirement in a frozen baseline, or named by a landed close | Refused, naming a superseding requirement; nothing is written |
| 3 | An edit to `statement`, `modules` or `user_facing` of an outcome with a frozen member | Refused, naming the reopening; nothing is written |
| 4 | An edit to `owner`, `depends_on`, `governed_by` or `feature` of that outcome | Accepted and recorded |
| 5 | The freezing order then closes, by each of proceed, redirect, pause and terminate | The lock still holds |
| 6 | A ledger holding an edit booked after the freeze with no reopening between | `gz validate --catalog` fails, naming the edit and the order |
| 7 | A requirement no order has frozen | The edit is accepted |

**C. `catalog-reopen-outcome`** (evidence: `tests/commands/test_catalog_reopen.py`; criteria 6 to 8 in `tests/test_work_package_run.py`)

Statement: `gz catalog reopen` returns an outcome with a frozen requirement to `designing` on the operator's words, naming the requirements to change and why, and unlocks only those. The `reopen` exit at the fix-cycle bound is accepted only when the act it names is on record: for a catalog requirement, a reopening that names it; for a repair requirement, which has no outcome to reopen, a repair requirement that supersedes it. Rationale: a locked record opens by the operator's act alone, and an exit reports an act that happened.

| # | State or input | Required outcome |
|---|---|---|
| 1 | An outcome with a frozen requirement, in any state but `withdrawn`, `released` included; the requirements named, why, the operator's words and an attestor | The outcome moves to `designing`; its `outcome_transitioned` event holds all four; its release record is unchanged |
| 2 | After it, an edit to a named requirement or to the outcome's own locked fields, and an edit to a member not named | The first two are accepted; the third is refused |
| 3 | A live order's frozen baseline still holds a named requirement | Its edit stays refused until that order closes |
| 4 | An order later freezes a member of the reopened outcome | That requirement and the outcome's fields lock again |
| 5 | A missing name, reason, words or attestor; a requirement of another outcome; an outcome with nothing frozen; a withdrawn outcome | Refused; nothing is written |
| 6 | `gz wp unblock --exit reopen` on a catalog requirement with no reopening naming it since the stop | Refused, naming `gz catalog reopen`; with one on record, accepted |
| 7 | The same exit on a repair requirement with no requirement superseding it written since the stop | Refused, naming `gz wp req new --supersedes`; with one on record, accepted |
| 8 | After either exit | The original requirement is still at its bound; the superseding one starts clean |

**D. `catalog-withdraw-outcome`** (evidence: `tests/commands/test_catalog_withdraw.py`)

Statement: `gz catalog withdraw` moves a whole outcome to the terminal state `withdrawn` and sets it retired, on the operator's words, from any state before `released`, once no open package names it. No order's Gate 5 decision withdraws an outcome. Its requirements stay its members, locked. Rationale: an outcome that will not be delivered leaves by one act of the operator, with its history whole.

| # | State or input | Required outcome |
|---|---|---|
| 1 | An outcome in any state before `released`, `blocked` and `deferred` included; no open package naming it; the operator's words and an attestor | The state is `withdrawn`, `retired` is true, and the event holds the words and attestor |
| 2 | An open package names the outcome | Refused, naming the package and each of its orders still open; nothing is written |
| 3 | An order closes as terminate, then its package closes | Neither moves the outcome; the withdrawal is then accepted |
| 4 | A released outcome, one already withdrawn, or missing words or attestor | Refused; nothing is written |
| 5 | After withdrawal: an edit to it or its requirements, a move, a reopening, a new requirement, a new package naming it, or a new admission under its code | Each is refused; its requirements still name it as their outcome |

### Draft 3: the repair order `catalog-verbs-after-entry`

**Package:** `RP-0005-work-packages`. **Binds:** requirements A to D.

**Purpose.** Restore governed change to catalog records after admission: edit, freeze lock, reopen and withdraw, each on the ledger, so no record needs a hand edit and `OUT-0001` can later be withdrawn.

**Procedure.** Tests first, one requirement at a time, one commit per task with its `Task:` trailer.
1. A: the `catalog_edited` event on its registration surfaces with its producer probe; the starting records of repair requirements; the edit verb; the replay in `gz validate --catalog`; proof, approval and fix-cycle readers that ignore the counter's value.
2. B: the lock in the edit verb and in the replay, with an edit booked after a freeze as the negative control.
3. C: the reopen verb, then the exit check in `gz wp unblock`.
4. D: the withdraw verb.
5. One outcome on a temporary catalog taken through an edit, a freeze, a refused edit, a reopening, an order's terminate, a package close and a withdrawal.

Each verb books on the ledger before the store changes, under the one write lock, as admission does. Manpages, runbook, the `gz-catalog` and `gz-wp` skills and the feature file change with the code they describe. The lock and the replay are controls and declare their mode-contract entry in `docs/governance/harbor-ro5-work-packages.md`; the verbs are not guards.

**Corrections to the governing page, in the same order.** `docs/governance/harbor-ro5-work-packages.md` gets dated notes beside its ruling 4 (proof reset), its ruling 7 (Gate 5 terminate) and its planned package close that moves the outcome, each naming the later ruling. The original text stays.

**Clears, once closed as proceed.** Contract line 3033, after its text is corrected for `gz catalog transition`, landed, and for package close moving the outcome, overtaken; and line 3048.

**Out of scope.** Any change to `OUT-0001` or its requirements; building the addendum; the rename to `edits` (line 3098); RP-0005's outcomes list, change rungs and *task card* lines; the passage updates.

**Paths the package does not declare yet.** Adding them is a change order on the operator's words, before the freeze:
- `src/gzkit/commands/catalog.py`, `src/gzkit/commands/catalog_lifecycle.py`, `src/gzkit/commands/catalog_req.py`, `src/gzkit/commands/catalog_intake.py`, `src/gzkit/cli/parser_catalog.py`, and a new command module for the three verbs
- `src/gzkit/commands/wp_req.py`, `src/gzkit/work_package_run.py`, `src/gzkit/order_ledger.py`
- `src/gzkit/governance/trust_audits/catalog.py`, `src/gzkit/schemas/catalog_reqs.json`, `src/gzkit/schemas/catalog_outcomes.json`
- Event registration: `src/gzkit/ledger_events.py`, `src/gzkit/ledger_producer_probe.py`, `src/gzkit/schemas/ledger.json`, `src/gzkit/governance/trust_audits/events.py`, `src/gzkit/ontology/corpus.py`
- `.gzkit/skills/gz-catalog/`, `features/catalog.feature`, `docs/user/runbook.md`, `docs/user/manpages/wp-req-new.md`, `docs/user/manpages/wp-unblock.md`, `docs/user/manpages/wp-dispatch.md`, and new manpages for the three verbs
- The test files named under each requirement

### How the drafts answer the Workshop's three points

**Edits.** The wording is now "editorial clarification of wording or criteria with the obligation unchanged" (`docs/governance/ieee/requirements-model.md` line 200; RP-12 ruling 31). A2 keeps proof.

**Contract line 3048, both findings.**

| Finding | Today | Draft |
|---|---|---|
| The `reopen` exit is not checked against a reopening | The exit is accepted on the operator's words alone | C6 for catalog requirements, C7 for repair requirements |
| A hand-raised counter resets the fix-cycle count | The count is keyed on requirement and counter value | A6 keys it on the requirement; A7 also fails the hand edit |

A6 is needed even without a hand edit: a legitimate edit raises the same counter. RO-14 ruling 15 let a reopening start the count clean; RP-12 ruling 89 withdrew that route for a stopped order's requirement because an editorial amendment resets no count, and leaves a superseding requirement as the way past the bound. The drafts apply that to both kinds of requirement.

**Withdrawal and the October 31 exception.** The later rulings settle it; no ruling names the exception itself, so this is a reading of four of them together.
- Ruling 7 of 2026-10-31 let a withdrawal run under an open package only as that package's Gate 5 terminate. A package then delivered one outcome and held its own Gate 5.
- RP-12 ruling 30 (2026-11-04) put Gate 5's decisions on the order. Terminate withdraws the order; its requirement "returns to the package unbound, to be rebundled". That presumes the outcome lives on.
- Requirements model § 13.6 (2026-12-16) governs earlier statements in the model: each order records its own Gate 5, and the operator closes the package by a separate act.
- So the act the exception named no longer exists at the package, and at the order it no longer withdraws an outcome. The rest of ruling 7 stands: refused while a package is open.

What happens, step by step: an open order means an open package, so the withdrawal is refused and names both. An order still `opened` closes directly as terminate; a frozen or commenced one reaches `accepted` first (RP-12 ruling 74). Its requirements return unbound and stay locked, and the outcome keeps its state. The operator then closes the package, and may then withdraw the outcome. Two runtime gaps belong to RP-14 (contract line 3043): `gz wp close` still takes a Gate 5 decision on a work package in its older form, though it moves no outcome; and a work package that holds orders has no close yet. Until that lands, an outcome with such a package open cannot be withdrawn, and D3 is tested on ledger rows written for the test. `OUT-0001` has no package, so it is not affected.

### Points in the drafts that go beyond the rulings' text

- A8: repair requirements have no starting record on the ledger, so without one a hand edit to them could not be caught.
- A2: an editorial edit leaves the specification approval in force. Today's reader compares counter values and would call it stale.
- A4: a requirement's kind is not editable. Ruling 4 of 2026-10-31 grouped kind with the obligation, and an obligation change is now a new requirement.
- B2: a requirement named by a landed close is locked like a frozen one.
- A3: `significant` and `decided_by` are editable because the ASR ruling of 2026-12-22 wants both settable after admission ("close those two gaps"). Its other half, a view from an ADR to the requirements it decides, is not in this order.
- C3: a reopening does not loosen a baseline a live order is still working to.

## Decisions Made

- [operator-ruled] RP-0005's initiation (verbatim: "Yes, initiate `RP-0005-work-packages` for **catalog verbs after entry**. Then bring me the proposed issue, repair requirement, and `catalog-verbs-after-entry` repair order together so I can review their scope in one pass. Keep the stop before freeze.").
- [operator-ruled] Who checks before repeating work on the Addendum (verbatim: "For the Addendum, checking the ledger and worktree before repeating work is an agent responsibility. Surface a question to me when the check finds an ambiguity that needs my decision.").
- [operator-ruled] What an edit is (verbatim: "For edits, use “editorial clarification of wording or criteria with the obligation unchanged.”").
- [operator-ruled] Line 3048 (verbatim: "Include the reopen exit check and show how the draft addresses both findings on line 3048.").
- [operator-ruled] What stays held (verbatim: "Hold issue filing, attachment, requirement writes, and order opening for my approval of the complete package. Keep the stop before freeze.").
- [agent-chose] Read the later rulings as settling the October 31 withdrawal exception, and brought no choice; the reasoning is in § Important Context for the operator to check.
- [agent-chose] Put the whole package in this handoff, so it can be reviewed in the checkout.

## Immediate Next Steps

1. Read the operator's ruling on the package in § Important Context. Before repeating anything, check the ledger and the worktree. Stop before any freeze.
2. On approval of the complete package: file the issue through `ghi-author`, attach it to `RP-0005-work-packages`, write the four repair requirements with `gz wp req new`, and open the order with `gz wp order new`.
3. Bring the operator the change order that adds the undeclared paths, then the independent nine-criteria review of the four requirements, then the freeze, each as its own decision.
4. Once the order has an id, bring the operator the passage updates listed in the preceding handoff.

## Pending Work / Open Loops

Decisions the operator holds, each brought separately:
- Approval of the complete package: filing and attaching the issue, writing the requirements, opening the order.
- The change order widening RP-0005's paths, and any freeze.
- Renewing the expired MX lease, through gz-mx.
- The names of the addendum's verb and its three ledger events.
- Withdrawing `OUT-0001` and admitting its replacement, after the withdraw verb lands.
- Pushing the local commits to origin.

Other loops:
- The preceding handoff's list stands: the older design in `docs/design/briefs/SPEC-operator-addendum.md`, `RP-0011-intake`'s out-of-date procedure, the other packages' slices without orders, and the live passages still using the old slice word.
- A work package that holds orders has no close yet (contract line 3043, RP-14).

## Verification Checklist

- `uv run gz wp show RP-0005-work-packages` reads initiated, with no issue and no order.
- `git log -1 --format=%h -- data/catalog` still names `23cb54254`: the catalog is unchanged.
- `uv run gz validate --catalog` passes.
- `uv run gz catalog --help` lists no `edit`, `reopen` or `withdraw`: nothing is built.

## Evidence / Artifacts

- `.gzkit/ledger.jsonl`
- `.gzkit/handoffs/20261223T014838Z-addendum-design-basis-approved-rp0005-next.md`
- `docs/governance/harbor-pilotage-candidate-2026-10-15.md`, `docs/governance/harbor-ro5-work-packages.md`, `docs/governance/harbor-ro12-contractor-kit.md`, `docs/governance/harbor-ro14-obpi-forward-migration.md`
- `docs/governance/ieee/requirements-model.md`
- `data/catalog/reqs.json`, `data/catalog/work_packages.json`
- `src/gzkit/catalog_ledger.py`, `src/gzkit/work_package_run.py`, `src/gzkit/order_ledger.py`

## Shift Turnover

Composed from the ledger as it stood at 2026-12-23T07:10:50+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

3310 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
