<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# RO-0004: replacements for four requirements (draft, 2026-12-23)

**Draft for the operator. Nothing here is written to the catalog, booked or frozen.** The independent nine-criteria review of `REQ-0019` to `REQ-0023` (receipt `arb-step-specreview-d697c219d1a14e43a55fefa7a836ba3f`) passed `REQ-0023` and failed the other four on seven findings, B1 to B7. This draft replaces those four. `REQ-0023-catalog-resume-refuses-altered` stands as approved.

**Route.** RP-12 ruling 48: until the edit verb exists, *"an unfrozen repair REQ written in error is left unbound and a corrected one written beside it"*. Each replacement would carry `--supersedes`, so the record names its successor and no order can freeze the old one. All four are `BEHAVIOR`, held on `RP-0005-work-packages`, answering #1455. The next free ids are expected to be `REQ-0024` to `REQ-0027`.

**Two words used throughout.**

- **Last booked form:** a record's recorded start, as changed since by the recorded acts of the catalog's own verbs: an edit, a specification approval, a withdrawal. It is the form `REQ-0023` reads against.
- **Bound:** a requirement is bound when an order's freeze or a work package's own freeze holds it, or a landed close names it.

## Two decisions, both ruled

**Decision 1 (finding B3): a record whose start cannot be proven. Ruled A on 2026-12-23** (operator, verbatim: *"a"*)**.** The original text covered *"the eleven already in the store"*. There are now sixteen repair requirements with no start on the ledger, and these four would make twenty. What the first eleven held before their first commits is unresolved.

- **A (ruled, and drafted):** book the earliest committed content as the start, marked *unverified*. The check names it on every run without failing, so other catalog work continues, and any later hand edit to it still fails. The mark clears only on the operator's words.
- **B:** book nothing for it. The check names it, but a later hand edit to it goes unseen.
- **C:** the check fails until the operator rules on each. Until then, every catalog writer that runs the full check is refused.

**Decision 2 (finding B5): a package's own freeze. Ruled A on 2026-12-23, as a temporary measure, with B to follow** (operator, verbatim: *"yes, approve it with the line 3043 addition"*)**.** The requirements model says a work package holds no baseline of its own, but `gz wp freeze` still freezes one for a work package with no orders.

- **A (ruled, and drafted):** the lock counts either freeze. Nothing bound escapes, whichever path is used. The package half is temporary: contract line 3043 now clears only once `gz wp freeze` no longer freezes requirements for a work package.
- **B (follows A, under line 3043):** `gz wp freeze` stops taking a baseline. That matches the model, but it removes the only path a work package can run on today, because a work order's dispatch, block and unblock are not built.

## 1. `catalog-edit-on-record`, superseding `REQ-0019-catalog-edit-recorded`

**Statement.** An admitted outcome, catalog requirement or repair requirement is edited only through `gz catalog edit`, which records the field, the content before and after, who made the edit and who approved it. An edit to a requirement's statement or criteria is an editorial clarification with the obligation unchanged; it raises the counter by one and resets neither proof nor the fix-cycle count. A changed obligation is a new requirement that supersedes the old. Every stored record is read against its last booked form, its recorded start as changed since by the recorded acts of the catalog's own verbs, and a record in any other form fails `gz validate --catalog`. Rationale: every change to what was promised has a history, and none quietly discards evidence or a bound.

| # | State or input | Required outcome | Evidence |
|---|---|---|---|
| 1 | A record no lock holds, an editable field, new content and a named approver | The store holds the new content, and one `catalog_edited` event holds the subject, field, before, after, editor and approver | `tests/commands/test_catalog_edit.py` |
| 2 | A clarification of a requirement's statement or criteria | The counter rises by one; a SATISFIED proof still reads SATISFIED; the specification approval in force stays in force | `tests/commands/test_catalog_edit.py` |
| 3 | An edit to any other editable field. These are the only ones: `member_of`, `derives_from`, `applies_to`, `significant` and `decided_by` of a catalog requirement; `aligns_to` of a repair requirement; `statement`, `modules`, `user_facing`, `owner`, `depends_on`, `governed_by` and `feature` of an outcome | It is recorded and raises no counter | `tests/commands/test_catalog_edit.py` |
| 4 | An edit to any field criteria 2 and 3 do not name, `retired`, `specification`, `source`, `kind`, the counter and `held_on` among them | Refused, naming the route that changes it, or that none does; nothing is written | `tests/commands/test_catalog_edit.py`, over every field of the three record models |
| 5 | An edit to an approved outcome's statement, or a `member_of` edit that takes a requirement out of or into an approved outcome | The approval of each outcome affected is due for renewal, and the renewal is accepted even when its specification and commit are unchanged | `tests/commands/test_catalog_edit.py` |
| 6 | No approver, unchanged content, or a record the catalog does not hold | Refused; nothing is written | `tests/commands/test_catalog_edit.py` |
| 7 | A requirement at the fix-cycle bound whose counter then rises, by the verb or by hand | The next implementing dispatch is still refused; only a superseding requirement starts a clean count | `tests/test_work_package_run.py` |
| 8 | A stored record, a repair requirement included, that differs from its last booked form, a hand-raised counter included | `gz validate --catalog` fails, naming the record and the field | `tests/governance/test_catalog.py` |
| 9 | A record whose `specification` was set by `gz catalog approve`, or whose `retired` was set by `gz catalog withdraw` | No finding | `tests/governance/test_catalog.py` |
| 10 | A repair requirement written by `gz wp req new` | Its start is booked before the store changes. If the store write then fails, `gz validate --catalog` names it, and a resume writes the booked record without booking again, or refuses if another value is stored | `tests/commands/test_wp_req.py` |
| 11 | Every repair requirement already in the store when this lands, however many | Each has a start on the ledger, established from verified history and never by copying its current value. One whose start cannot be substantiated is brought to the operator, and its earliest committed content is booked marked *unverified* | `tests/governance/test_catalog.py`, and for each record the history its start was verified against |
| 12 | A record whose start is marked *unverified* | `gz validate --catalog` names it on every run and does not fail for that; every catalog writer stays usable; an edit to that record is refused; a hand edit to it fails the check. The mark clears only on the operator's recorded words | `tests/governance/test_catalog.py` |
| 13 | Two edits, or an edit and a freeze, racing on one record | They run under the ledger's one write lock, and the later is checked against what the earlier wrote | `tests/commands/test_catalog_edit.py` |

## 2. `catalog-lock-on-binding`, superseding `REQ-0020-catalog-freeze-lock`

**Statement.** From the moment a requirement is bound, by an order's freeze, by a work package's own freeze while `gz wp freeze` still takes one, or by a landed close that names it, no field of it can be edited, and the lock holds after that order or package closes. While any member of an outcome is bound, the outcome's statement, modules and user-facing flag cannot be edited. Only a reopening unlocks a catalog requirement or those outcome fields. A repair requirement belongs to no outcome, so it stays locked, and a change to it is a requirement that supersedes it. A withdrawal locks an outcome and all its requirements, bound or not, for good. Rationale: work is judged against what was bound.

| # | State or input | Required outcome | Evidence |
|---|---|---|---|
| 1 | An edit to any field of a bound catalog requirement, `member_of` included, bound by an order's freeze and, separately, by a package's own | Refused, naming the order or package and `gz catalog reopen`; nothing is written | `tests/commands/test_catalog_edit.py` |
| 2 | An edit to a repair requirement bound by a freeze and, separately, by a landed close on an order that never froze | Refused, naming the order and a superseding requirement; nothing is written | `tests/commands/test_catalog_edit.py` |
| 3 | An edit to `statement`, `modules` or `user_facing` of an outcome with a bound member | Refused, naming the reopening; nothing is written | `tests/commands/test_catalog_edit.py` |
| 4 | An edit to `owner`, `depends_on`, `governed_by` or `feature` of that outcome | Accepted and recorded | `tests/commands/test_catalog_edit.py` |
| 5 | The freezing order then closes, by each of proceed, redirect, pause and terminate, or the freezing package closes | The lock still holds | `tests/commands/test_catalog_edit.py` |
| 6 | A ledger holding an edit booked after the record was bound, by a freeze of either kind or a landed close, with no reopening between that names that requirement; or after its outcome was withdrawn | `gz validate --catalog` fails, naming the edit and what locked the record | `tests/governance/test_catalog.py` |
| 7 | A requirement that nothing binds, in an outcome that is not withdrawn | The edit is accepted | `tests/commands/test_catalog_edit.py` |

## 3. `catalog-reopen-named`, superseding `REQ-0021-catalog-reopen-outcome`

**Statement.** `gz catalog reopen` returns an outcome with a bound requirement to `designing` on the operator's words, naming the requirements to change and why, and unlocks only those requirements and the outcome's own locked fields. What is on record of an earlier release stays. The `reopen` exit at the fix-cycle bound is accepted only when the act it names is on record: for a catalog requirement, a reopening that names it; for a repair requirement, which has no outcome to reopen, a repair requirement that supersedes it. Rationale: a locked record opens by the operator's act alone, and an exit reports an act that happened.

| # | State or input | Required outcome | Evidence |
|---|---|---|---|
| 1 | An outcome with a requirement bound by an order's freeze or a package's own, in any state but `withdrawn`, `released` and `designing` included; the requirements named, why, the operator's words and an attestor | The outcome is in `designing`; its `outcome_transitioned` event holds all four; no earlier event or record of a release changes | `tests/commands/test_catalog_reopen.py` |
| 2 | After it, an edit to a named requirement or to the outcome's own locked fields, and an edit to a bound member not named | The first two are accepted; the third is refused | `tests/commands/test_catalog_reopen.py` |
| 3 | An order or package not yet closed still holds a named requirement in its frozen baseline, or holds any member of the outcome | The edit to that requirement, or to the outcome's own locked fields, stays refused until it closes | `tests/commands/test_catalog_reopen.py` |
| 4 | A later freeze binds a member of the reopened outcome | That requirement and the outcome's fields lock again | `tests/commands/test_catalog_reopen.py` |
| 5 | A reopened outcome whose specification, commit and requirement set match its last approval | A new approval is owed and accepted | `tests/commands/test_catalog_reopen.py` |
| 6 | A missing name, reason, words or attestor; a requirement of another outcome; an outcome with nothing bound; a withdrawn outcome | Refused; nothing is written | `tests/commands/test_catalog_reopen.py` |
| 7 | `gz wp unblock --exit reopen` on a catalog requirement at the bound, with no reopening naming it since the stop | Refused, naming `gz catalog reopen`; with one on record, accepted | `tests/test_work_package_run.py`, reaching the bound, the reopening and the exit through the verbs, never on ledger rows written for the test |
| 8 | The same exit on a repair requirement with no requirement superseding it written since the stop | Refused, naming `gz wp req new --supersedes`; with one on record, accepted | `tests/test_work_package_run.py` |
| 9 | After either exit | The original requirement is still at its bound; the superseding one starts clean | `tests/test_work_package_run.py` |

## 4. `catalog-withdraw-undelivered`, superseding `REQ-0022-catalog-withdraw-outcome`

**Statement.** `gz catalog withdraw` moves a whole outcome that has never been released to the terminal state `withdrawn` and sets it retired, on the operator's words, once no open package names it. An outcome released at any time is never withdrawn, even after a reopening; retiring shipped behavior is a new outcome (RP-5 ruling 7). No order's Gate 5 decision withdraws an outcome. Terminating an order leaves the outcome in place; withdrawal is a separate act of the operator after the package closes. Its requirements stay its members, locked. A package is open from its initiation to its close. Rationale: an outcome that will not be delivered leaves by one act of the operator, with its history whole.

| # | State or input | Required outcome | Evidence |
|---|---|---|---|
| 1 | An outcome the ledger never shows released, in any state but `withdrawn`, `blocked` and `deferred` included; no open package naming it; the operator's words and an attestor | The state is `withdrawn`, `retired` is true, and the event holds the words and attestor | `tests/commands/test_catalog_withdraw.py` |
| 2 | An open package names the outcome | Refused, naming the package and each of its orders still open; nothing is written | `tests/commands/test_catalog_withdraw.py` |
| 3 | An order closes as terminate, then its package closes | Neither moves the outcome; the withdrawal is then accepted | `tests/commands/test_catalog_withdraw.py`, on ledger rows written for the test; this proves the withdrawal rule only, and is not evidence of a real package close, which is demonstrated when RP-14 supplies that close |
| 4 | An outcome now `released`, one released and then reopened, one already withdrawn, or missing words or attestor | Refused; nothing is written | `tests/commands/test_catalog_withdraw.py` |
| 5 | After withdrawal: an edit to it or to any of its requirements, bound or not; a move; a reopening; a new requirement; a new package naming it; the initiation of a package written before the withdrawal | Each is refused; its requirements still name it as their outcome | `tests/commands/test_catalog_withdraw.py` |
| 6 | After withdrawal, the next outcome admitted under the same capability | It takes a new code; the withdrawn one is never minted again | `tests/commands/test_catalog_withdraw.py` |
| 7 | A withdrawal racing a new package, or the initiation of one, on the same outcome | They run under the ledger's one write lock, and the later is refused on what the earlier wrote | `tests/commands/test_catalog_withdraw.py` |

Each evidence entry is a unit test on a temporary catalog and ledger, in the file named.

## Where each finding went

| Finding | Settled by | Where |
|---|---|---|
| B1: approvals and withdrawals reported as illegal changes | `REQ-0023` criterion 6, as approved | 1, statement and criteria 8 and 9 |
| B2: `retired`, `specification` and `source` open to edit | RP-5 ruling 7 and the approval rule; the editable fields are now a closed list | 1, criteria 3 and 4 |
| B3: "the eleven", and a start that cannot be proven | Decision 1, ruled A | 1, criteria 10 to 12 |
| B4: landed closes locked and unlocked at once | `REQ-0020` criterion 2, as approved | 2, statement and criteria 2, 6 and 7 |
| B5: a package's own freeze unseen | Decision 2, ruled A with B to follow | 2, criteria 1, 5 and 6; 3, criteria 1, 3 and 7 |
| B6: a released outcome reopened, then withdrawn | RP-5 ruling 7 | 4, statement and criteria 1 and 4 |
| B7: edits after a withdrawal | `REQ-0022` criterion 5, as approved | 2, statement and criteria 6 and 7; 4, criterion 5 |

**Additions that are the agent's own,** from the reviewer's minor notes. Strike any you do not want:

- Renewing an approval with nothing else changed (1, criterion 5; 3, criterion 5). Today's code refuses it, so a renewal would be owed that nobody could give.
- `aligns_to` as the one other editable field of a repair requirement (1, criterion 3).
- Finishing a `gz wp req new` whose store write failed (1, criterion 10).
- No edit to a record while its start is unverified (1, criterion 12).
- The outcome's own fields also wait for live work to close (3, criterion 3).
- A package never initiated does not hold a withdrawal, and cannot be initiated after one (4, statement and criterion 5).
- A withdrawal racing a new package (4, criterion 7), the class #1451 names.

**Notes not taken up:**

- *Atomic.* The reviewer called the first and third joined, as minor. They stay whole: each one's parts share one replay or one act.
- *`gz catalog approve --resume` overwrites a hand-written `specification`.* It restores the value the operator approved. Left as it is.
- *The order's purpose and #1455 name the original four.* No verb edits an order. Its freeze would name the five it binds, and a comment on #1455 would record the replacements.
- *RP-5 ruling 4 has a kind change raise the counter.* The dated note the order already plans beside ruling 4 would cover it.

## What follows approval

The catalog writes the four replacements. The five the order would then bind (these four and `REQ-0023`) need a new nine-criteria review, since four of them would be new text. No new path is needed in the package's footprint beyond the test files already pending. Freeze and implementation stay separate.
