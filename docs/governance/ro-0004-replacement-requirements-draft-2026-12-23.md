<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# RO-0004: replacements for four requirements (2026-12-23)

**Approved and written to the catalog on 2026-12-23** (operator, verbatim: *"yes"*) as `REQ-0024` to `REQ-0027`, in the order below; `data/catalog/reqs.json` holds the text in force. Nothing is frozen. The independent nine-criteria review of `REQ-0019` to `REQ-0023` (receipt `arb-step-specreview-d697c219d1a14e43a55fefa7a836ba3f`) passed `REQ-0023` and failed the other four on seven findings, B1 to B7. This draft replaces those four. `REQ-0023-catalog-resume-refuses-altered` stands as approved. A second review, of this draft (receipt `arb-step-specreview-22b4605ed11a417bb3ae92ace779c162`), closed B1 to B7, passed the third, the fourth and `REQ-0023`, and failed the first two on three new findings, N1 to N3; the text below is corrected for them. A third review (receipt `arb-step-specreview-e5655cff03fc4d62bdffbdae177f24a4`) passed all five with no blocking finding and closed all ten. It read the four sections below word for word, so any change to them needs another.

**Route.** RP-12 ruling 48: until the edit verb exists, *"an unfrozen repair REQ written in error is left unbound and a corrected one written beside it"*. Each replacement would carry `--supersedes`, so the record names its successor and no order can freeze the old one. All four are `BEHAVIOR`, held on `RP-0005-work-packages`, answering #1455. Their ids are `REQ-0024` to `REQ-0027`.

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

**Statement.** An admitted outcome, catalog requirement or repair requirement is edited only through `gz catalog edit`, which records the field, the content before and after, who made the edit and who approved it. An edit to a requirement's statement or criteria is an editorial clarification with the obligation unchanged; it raises the counter, the field stored as `revision`, by one and resets neither proof nor the fix-cycle count. A changed obligation is a new requirement that supersedes the old. An edit that would break a rule of the catalog, or leave an approval owed that nobody could give, is refused. Every stored record is read against its last booked form, its recorded start as changed since by the recorded acts of the catalog's own verbs, and a record in any other form fails `gz validate --catalog`. Rationale: every change to what was promised has a history, and none quietly discards evidence or a bound.

| # | State or input | Required outcome | Evidence |
|---|---|---|---|
| 1 | A record no lock holds and whose start is not marked *unverified*, an editable field, new content no criterion below refuses, and a named approver | The store holds the new content, and one `catalog_edited` event holds the subject, field, before, after, editor and approver | `tests/commands/test_catalog_edit.py` |
| 2 | A clarification of a requirement's statement or criteria | The counter rises by one; a SATISFIED proof still reads SATISFIED; the specification approval in force stays in force | `tests/commands/test_catalog_edit.py` |
| 3 | An edit to any other editable field. These are the only ones: `member_of`, `derives_from`, `applies_to`, `significant` and `decided_by` of a catalog requirement; `aligns_to` of a repair requirement; `statement`, `modules`, `user_facing`, `owner`, `depends_on`, `governed_by` and `feature` of an outcome | It is recorded and raises no counter | `tests/commands/test_catalog_edit.py` |
| 4 | An edit to any field criteria 2 and 3 do not name, `retired`, `specification`, `source`, `kind`, the counter and `held_on` among them | Refused, naming the route that changes it, or that none does; nothing is written | `tests/commands/test_catalog_edit.py`, over every field of the three record models |
| 5 | An edit to an approved outcome's statement, or a `member_of` edit that takes a requirement out of or into an approved outcome, each approved outcome affected being in `designing`, `specified` or `verified` | The approval of each is due for renewal, and the renewal is accepted even when its specification and commit are unchanged | `tests/commands/test_catalog_edit.py` |
| 6 | The same edits where an approved outcome affected is in any other state, or would be left with no requirement | Refused, naming the outcome and its state; nothing is written | `tests/commands/test_catalog_edit.py`, over every other state |
| 7 | A `member_of` edit into an outcome that is `validated`, `released` or `withdrawn`, the states that take no new requirement | Refused, naming the outcome and its state; nothing is written | `tests/commands/test_catalog_edit.py` |
| 8 | New content that would make `gz validate --catalog` fail: an outcome the catalog does not hold, a `depends_on` cycle and a module naming no path among them | Refused with the finding it would cause; nothing is written | `tests/commands/test_catalog_edit.py` |
| 9 | No approver, unchanged content, or a record the catalog does not hold | Refused; nothing is written | `tests/commands/test_catalog_edit.py` |
| 10 | A requirement at the fix-cycle limit whose counter then rises, by the verb or by hand, both where the run in hand goes on and where a later freeze takes the requirement at the raised counter | The next implementing dispatch is still refused; only a superseding requirement starts a clean count | `tests/test_work_package_run.py` |
| 11 | A stored record, a repair requirement included, that differs from its last booked form, a hand-raised counter included | `gz validate --catalog` fails, naming the record and the field | `tests/governance/test_catalog.py` |
| 12 | A record whose `specification` was set by `gz catalog approve`, or whose `retired` was set by `gz catalog withdraw` | No finding | `tests/governance/test_catalog.py` |
| 13 | A repair requirement written by `gz wp req new` | Its start is booked before the store changes. If the store write then fails, `gz validate --catalog` names it, and a resume writes the booked record without booking again, or refuses if another value is stored | `tests/commands/test_wp_req.py` |
| 14 | Every repair requirement already in the store when this lands, however many | Each has a start on the ledger, established from verified history and never by copying its current value. One whose start cannot be substantiated is brought to the operator, and its earliest committed content is booked marked *unverified* | `tests/governance/test_catalog.py`, and for each record the history its start was verified against |
| 15 | A record whose start is marked *unverified* | `gz validate --catalog` names it on every run and does not fail for that; every catalog writer stays usable; an edit to that record is refused; a hand edit to it fails the check | `tests/governance/test_catalog.py` |
| 16 | The operator accepts an *unverified* start, on their recorded words and an attestor; and the same with either missing | The first clears the mark, books both, changes no content, and the record is then edited as any other; the second is refused and nothing is written | `tests/commands/test_catalog_edit.py` |
| 17 | Any two of an edit, a freeze of either kind, a landed close, a reopening and a withdrawal, racing on one record or its outcome | They run under the ledger's one write lock, and the later is checked against what the earlier wrote | `tests/commands/test_catalog_edit.py` |

## 2. `catalog-lock-on-binding`, superseding `REQ-0020-catalog-freeze-lock`

**Statement.** From the moment a requirement is bound, by an order's freeze, by a work package's own freeze while `gz wp freeze` still takes one, or by a landed close that names it, no field of it can be edited, and the lock holds after that order or package closes, and after that verb stops taking one. While any member of an outcome is bound, the outcome's statement, modules and user-facing flag cannot be edited. Only a reopening unlocks a catalog requirement or those outcome fields. A repair requirement belongs to no outcome, so it stays locked, and a change to it is a requirement that supersedes it. A withdrawal locks an outcome and all its requirements, bound or not, for good. Rationale: work is judged against what was bound.

| # | State or input | Required outcome | Evidence |
|---|---|---|---|
| 1 | An edit to any field of a bound catalog requirement, `member_of` included, bound by an order's freeze and, separately, by a package's own | Refused, naming the order or package and `gz catalog reopen`; nothing is written | `tests/commands/test_catalog_edit.py` |
| 2 | An edit to a repair requirement bound by a freeze and, separately, by a landed close on an order that never froze | Refused, naming the order and a superseding requirement; nothing is written | `tests/commands/test_catalog_edit.py` |
| 3 | An edit to `statement`, `modules` or `user_facing` of an outcome with a bound member | Refused, naming the reopening; nothing is written | `tests/commands/test_catalog_edit.py` |
| 4 | An edit to `owner`, `depends_on`, `governed_by` or `feature` of that outcome | Accepted and recorded | `tests/commands/test_catalog_edit.py` |
| 5 | The freezing order then closes, by each of proceed, redirect, pause and terminate, or the freezing package closes | The lock still holds | `tests/commands/test_catalog_edit.py` |
| 6 | A ledger holding a booked edit that the lock refused at the moment it was booked. Each is its own case: a bound catalog requirement with no later reopening naming it; a bound repair requirement; an outcome's `statement`, `modules` or `user_facing` with a member bound and no later reopening of that outcome; any of these after a reopening, while an order or package not yet closed still holds the requirement or, for the outcome's fields, any member; an outcome or any of its requirements after its withdrawal | `gz validate --catalog` fails, naming the edit and what locked the record | `tests/governance/test_catalog.py`, one test per case |
| 7 | A ledger holding an edit the lock allowed when it was booked: criterion 4's, criterion 9's, and one after a reopening that named the requirement, once nothing live holds it | No finding, whatever binds the record afterwards | `tests/governance/test_catalog.py` |
| 8 | A `member_of` edit that would move an unbound requirement into a withdrawn outcome | Refused, naming the withdrawal; nothing is written | `tests/commands/test_catalog_edit.py` |
| 9 | A requirement that nothing binds, in an outcome that is not withdrawn, and an edit no other rule refuses | The edit is accepted | `tests/commands/test_catalog_edit.py` |

## 3. `catalog-reopen-named`, superseding `REQ-0021-catalog-reopen-outcome`

**Statement.** `gz catalog reopen` returns an outcome with a bound requirement to `designing` on the operator's words, naming the requirements to change and why, and unlocks only those requirements and the outcome's own locked fields. What is on record of an earlier release stays. The `reopen` exit at the fix-cycle limit is accepted only when the act it names is on record: for a catalog requirement, a reopening that names it; for a repair requirement, which has no outcome to reopen, a repair requirement that supersedes it. Rationale: a locked record opens by the operator's act alone, and an exit reports an act that happened.

| # | State or input | Required outcome | Evidence |
|---|---|---|---|
| 1 | An outcome with a requirement bound by an order's freeze or a package's own, in any state but `withdrawn`, `released` and `designing` included; the requirements named, why, the operator's words and an attestor | The outcome is in `designing`; its `outcome_transitioned` event holds all four; no earlier event or record of a release changes | `tests/commands/test_catalog_reopen.py` |
| 2 | After it, an edit to a named requirement or to the outcome's own locked fields, and an edit to a bound member not named | The first two are accepted; the third is refused | `tests/commands/test_catalog_reopen.py` |
| 3 | An order or package not yet closed still holds a named requirement in its frozen baseline, or holds any member of the outcome | The edit to that requirement, or to the outcome's own locked fields, stays refused until it closes | `tests/commands/test_catalog_reopen.py` |
| 4 | A later freeze binds a member of the reopened outcome | That requirement and the outcome's fields lock again | `tests/commands/test_catalog_reopen.py` |
| 5 | A reopened outcome whose specification, commit and requirement set match its last approval | A new approval is owed and accepted | `tests/commands/test_catalog_reopen.py` |
| 6 | A missing name, reason, words or attestor; a named requirement of another outcome, or one that nothing binds; an outcome with nothing bound; a withdrawn outcome | Refused; nothing is written | `tests/commands/test_catalog_reopen.py` |
| 7 | `gz wp unblock --exit reopen` on a catalog requirement at the fix-cycle limit, with no reopening naming it since the stop | Refused, naming `gz catalog reopen`; with one on record, accepted | `tests/test_work_package_run.py`, reaching the limit, the reopening and the exit through the verbs, never on ledger rows written for the test |
| 8 | The same exit on a repair requirement with no requirement superseding it written since the stop | Refused, naming `gz wp req new --supersedes`; with one on record, accepted | `tests/test_work_package_run.py` |
| 9 | After either exit | The original requirement is still at its limit; the superseding one starts clean | `tests/test_work_package_run.py` |

## 4. `catalog-withdraw-undelivered`, superseding `REQ-0022-catalog-withdraw-outcome`

**Statement.** `gz catalog withdraw` moves a whole outcome that has never been released to the terminal state `withdrawn` and sets it retired, on the operator's words, once no open package names it. An outcome released at any time is never withdrawn, even after a reopening; retiring shipped behavior is a new outcome (RP-5 ruling 7). No order's Gate 5 decision withdraws an outcome. Terminating an order leaves the outcome in place; withdrawal is a separate act of the operator after the package closes. Its requirements stay its members, locked. A package is open from its initiation to its close. Rationale: an outcome that will not be delivered leaves by one act of the operator, with its history whole.

| # | State or input | Required outcome | Evidence |
|---|---|---|---|
| 1 | An outcome the ledger never shows released, in any state but `withdrawn`, `blocked` and `deferred` included; no open package naming it; the operator's words and an attestor | The state is `withdrawn`, `retired` is true, and the event holds the words and attestor | `tests/commands/test_catalog_withdraw.py` |
| 2 | An open package names the outcome | Refused, naming the package and each of its orders still open; nothing is written | `tests/commands/test_catalog_withdraw.py` |
| 3 | An order closes as terminate, then its package closes | Neither moves the outcome; the withdrawal is then accepted | `tests/commands/test_catalog_withdraw.py`, on ledger rows written for the test; this proves the withdrawal rule only, and is not evidence of a real package close, which is demonstrated when RP-14 supplies that close |
| 4 | An outcome now `released`, one released and then reopened, one already withdrawn, or missing words or attestor | Refused; nothing is written | `tests/commands/test_catalog_withdraw.py` |
| 5 | After withdrawal: an edit to it or to any of its requirements, bound or not; a move; a reopening; a new requirement; a requirement moved in from another outcome; a new package naming it; the initiation of a package written before the withdrawal | Each is refused; its requirements still name it as their outcome | `tests/commands/test_catalog_withdraw.py` |
| 6 | After withdrawal, the next outcome admitted under the same capability | It takes a new code; the withdrawn one is never minted again | `tests/commands/test_catalog_withdraw.py` |
| 7 | A withdrawal racing a new package, or the initiation of one, on the same outcome | They run under the ledger's one write lock, and the later is refused on what the earlier wrote | `tests/commands/test_catalog_withdraw.py` |

Each evidence entry is a unit test on a temporary catalog and ledger, in the file named.

**A package written and never initiated, ruled 2026-12-28** (operator, verbatim: *"A"*, to "Do you rule A, that a package written but never initiated does not block a withdrawal?"): `REQ-0027` criterion 7's *"the later is refused on what the earlier wrote"* holds where what the earlier wrote blocks the later. A withdrawal that wins refuses the new package and the initiation; an initiation that wins refuses the withdrawal. A package only written is not open (criteria 1 and 2, and the statement), so the withdrawal that follows it is accepted, and that package's initiation is then refused. Raised by the order's closing review, finding `ro0004-withdrawal-race-allows-both-package-write-and-withdrawal`. Options put: A, this; B, a written package blocks a withdrawal too, by a new requirement.

**A known limit of the reopen exit, accepted 2026-12-28** (operator, verbatim: *"I choose A"*, to "Accept it for now"): `REQ-0026` criterion 8 fails in one case. A successor's store write fails, its start is voided, the stop is booked, and the start is then reinstated and the write finished; the exit refuses it as not written since the stop. It books nothing false, and writing another successor gets past it. Raised by the third closing review, finding `ro0004-reopen-exit-refuses-successor-written-after-reinstatement`, and listed as `DSC-0020`.

## What this work is for, confirmed 2026-12-28

Written late, after the build and three reviews, and confirmed by the operator (verbatim: *"confirm, I like how requirements are tool-managed."*). The page before Gate 5 is compared with this.

**What gzkit will be able to do.** Once a requirement is in the catalog, the operator can manage it through commands, with every change on the record:

- Edit it, with a note of who changed what and who approved it.
- Trust that it locks once work is judged against it.
- Reopen it on the operator's word, naming what may change and why.
- Withdraw an outcome that will never ship, unless a package for it is already underway. One that was only written down doesn't count.

**What is left alone.** The one outcome already in the catalog isn't touched. The later paths aren't started. The missing list of 11 unverified requirements and the case waived for `REQ-0023` wait for a small follow-up order, whose two requirements the operator has approved.

**How the work finishes.** RO-0004 stays whole and doesn't restart. Reviews are over after three rounds. Only a problem that could happen in normal use, or damage the ledger or the sign-off, holds it up. The rest go to the operator as one list.

**How the operator will know it worked.** One plain page with a real command to run, before the sign-off is asked for.

## Where each finding went

| Finding | Settled by | Where |
|---|---|---|
| B1: approvals and withdrawals reported as illegal changes | `REQ-0023` criterion 6, as approved | 1, statement and criteria 11 and 12 |
| B2: `retired`, `specification` and `source` open to edit | RP-5 ruling 7 and the approval rule; the editable fields are now a closed list | 1, criteria 3 and 4 |
| B3: "the eleven", and a start that cannot be proven | Decision 1, ruled A | 1, criteria 13 to 16 |
| B4: landed closes locked and unlocked at once | `REQ-0020` criterion 2, as approved | 2, statement and criteria 2, 6 and 9 |
| B5: a package's own freeze unseen | Decision 2, ruled A with B to follow | 2, criteria 1, 5 and 6; 3, criteria 1, 3 and 7 |
| B6: a released outcome reopened, then withdrawn | RP-5 ruling 7 | 4, statement and criteria 1 and 4 |
| B7: edits after a withdrawal | `REQ-0022` criterion 5, as approved | 2, statement and criteria 6 and 9; 4, criterion 5 |
| N1: what an edit may write was never limited | The catalog's own rules, and the states that take no new requirement (`_ADMITS_REQS`) | 1, statement and criteria 7 and 8; 2, criterion 8; 4, criterion 5 |
| N2: a renewal owed in a state that takes no approval | The approval grammar (`_APPROVABLE`), and its need of at least one requirement | 1, criteria 5 and 6 |
| N3: the replay missed edits the verb refuses | RP-5 tranche 6: the lock is enforced by the verb and replayed by the check | 2, criteria 6 and 7 |

**Additions that are the agent's own,** from the reviewer's minor notes. Strike any you do not want:

- Renewing an approval with nothing else changed (1, criterion 5; 3, criterion 5). Today's code refuses it, so a renewal would be owed that nobody could give.
- `aligns_to` as the one other editable field of a repair requirement (1, criterion 3).
- Finishing a `gz wp req new` whose store write failed (1, criterion 13).
- No edit to a record while its start is unverified (1, criterion 15), and the act that clears the mark (1, criterion 16).
- The outcome's own fields also wait for live work to close (3, criterion 3).
- A package never initiated does not hold a withdrawal, and cannot be initiated after one (4, statement and criterion 5).
- A withdrawal racing a new package (4, criterion 7), the class #1451 names.

- Refusing, rather than queueing, an edit that would make an approval due in a state that takes none (1, criterion 6). The state changes first, then the edit is made.

**Notes not taken up:**

- *Atomic.* The reviewer called the first and third joined, as minor. They stay whole: each one's parts share one replay or one act.
- *`gz catalog approve --resume` overwrites a hand-written `specification`.* It restores the value the operator approved. Left as it is.
- *The order's purpose and #1455 name the original four.* No verb edits an order. Its freeze would name the five it binds, and a comment on #1455 would record the replacements.
- *RP-5 ruling 4 has a kind change raise the counter.* The dated note the order already plans beside ruling 4 would cover it.

- *Outcomes that depend on a withdrawn one.* The record stays, so the link still resolves. What a dependant should then do is outside this order.
- *`REQ-0023` says a verb's change is "never reported", and its criterion 8 reports an unfinished one.* The criterion is the specific rule and you approved both; it is left as it is.
- *Unnamed acts.* The resume of `gz wp req new`, the act that books the existing starts and the act that clears the mark have no names yet. Names of new verbs are yours, asked at the start of the build.

**Named at the start of the build, 2026-12-27** (operator, choosing the recommended option each time, verbatim: *"A"*, *"A"*, *"A"*):

- The resume of a repair requirement's write: `gz wp req new <WP-id> --resume <REQ-id>`.
- The act that books an existing repair requirement's start: `gz wp req record-start <REQ-id> --commit <sha> [--unverified]`.
- The operator's act that clears the *unverified* mark: `gz wp req accept-start <REQ-id> --attestor <human> --operator-text "<words>"`.

**The ledger names, ruled 2026-12-27** (operator, verbatim: *"A"*, to keeping all three):

- `repair_req_started`: the event recording a repair requirement's first form.
- `repair_req_start_accepted`: the event recording the operator's acceptance of an *unverified* start.
- `reopened`: the field of `outcome_transitioned` listing the requirements a reopening unlocks.

**A ledger correction and the lock, ruled 2026-12-27** (operator, verbatim: *"A"*, to "only a void unlocks"): a voided freeze, landed close or withdrawal never bound or withdrew anything, so it locks nothing. A discharged one did happen, and the lock holds. Options put: A, this; B, neither unlocks; C, both do.

**A voided admission and membership, ruled 2026-12-28** (operator, verbatim: *"A"*, to "It doesn't belong"): a catalog requirement whose admission is voided was never admitted, so it is no member of its outcome while the void stands. It does not lock the outcome's `statement`, `modules` or `user_facing` under `REQ-0025`, and its leaving a withdrawn outcome is no locked edit. A freeze that named it did happen, so the requirement itself stays locked. Criterion 6 judges an edit by what stood when it was booked. **Known limit:** an edit booked around the verb while the admission is void is not reported as locked, then or after the admission is reinstated; the check fails for the missing start until then. `gz catalog edit` refuses every such edit. Raised by the final review of `REQ-0025`, which read it the other way. Options put: A, this; B, it belongs and the gap is waived; C, it belongs and a new requirement fixes it first.

## Carried to the build, from the third review

Eight minor notes, none blocking. The requirement text is left as reviewed; these go into the order's risk note at the freeze and the closing reviewer's brief:

- **A stored record with no start on the ledger,** written by hand or already in an adopter's store. The first requirement's statement makes it fail the check, but no criterion plants the case, so an implementation could skip it and pass. The build must test it.
- One case of the first requirement's criterion 10, the counter raised by the verb while a run goes on, can be shown only on a fixture, because the lock refuses that edit.
- A reopened requirement moved to another outcome is still bound, so it locks that outcome's fields until it is reopened too.
- The tests of the lock's criterion 7 should also cover an outcome's own fields, before any member is bound and after a reopening.
- `validated` is derived, never booked, so tests of it show the literal state only.
- Accepting an *unverified* start on a record that has since been altered leaves the check failing.
- The first requirement's criterion 6 governs where it and criterion 5 both fit.
- Two acts still need names, as listed above.

## What follows approval

The catalog writes the four replacements. The third review is the nine-criteria review of the five the order would then bind (these four and `REQ-0023`), as long as the catalog text matches the text reviewed. No new path is needed in the package's footprint beyond the test files already pending. Freeze and implementation stay separate.

## The plain page before sign-off (2026-12-29)

**1. What can gzkit do now that it could not before?**

Once a requirement is in the catalog, you can manage it by command, and every change goes on the record:

- **Edit it.** The record keeps what changed, who changed it and who approved it.
- **Trust the lock.** Once work is judged against a requirement, it can no longer be edited.
- **Reopen it.** On your words, naming which requirements may change and why. Nothing else unlocks. A repair requirement is never reopened; a new one replaces it.
- **Withdraw an outcome that will never ship.** On your words, for good. Refused if it ever shipped, or if a package for it is underway.

If someone changes a catalog file by hand, the catalog check says so. While we are in drydock it warns and does not block.

**2. Show it with one real command.**

This tries to weaken a requirement that is already locked. It is safe to run:

```bash
uv run gz catalog edit REQ-0024 --field statement --value "Something easier." --editor g0 --approver g0
```

Run on 2026-12-29, gzkit refused it, named the order that locked the requirement, said how to replace the requirement instead, and wrote nothing.

**3. What could break?**

- **These commands are new to real use.** Edit, reopen and withdraw have run in tests and temporary projects, never on your real catalog.
- **A save that fails halfway is the weak spot.** gzkit notes that a save is starting, but never that it finished, so after a failure it sometimes has to guess. Reopening broke here in all three reviews. The known cases left refuse something they should allow, or need someone to have edited a file by hand.
- **Renewing an approval with a different specification document is refused.** You could meet this in ordinary use. It was there before this work.

**4. What did we accept or save for later?**

- **Accepted by you:** one rare case where the way out of a stopped repair is refused after a failed save. Writing another replacement requirement gets past it.
- **Waived by you:** a check that undoes code to see if a test fails. It was stopped before it finished, so it shows nothing either way. You ruled that checks of this kind are chores and never hold up an order. gzkit now follows that ruling when it accepts and closes an order: the check still shows as not signed, and nothing waits on it.
- **Allowed once by you:** that change put this work's four proofs out of date, and the tool makes new proofs by breaking code on purpose. You let them run one more time. Taking that demand out of the proofs waits until this order closes.
- **Taken out of this sign-off by you:** the requirement about finishing interrupted saves safely. It is built, with one gap: some values written by hand get past it.
- **Saved, with your approval:** a small follow-up order with two requirements. One closes that gap. The other keeps the list of 11 unverified requirements showing when a catalog file is malformed.
- **For you to rule on:** the list below.

**5. What should you look at first?**

Run the command above, and read whether the refusal makes sense to you. Then read the first row of the list below.

### Compared with what was said before the work

The statement above was confirmed on 2026-12-28, after the build, so this is a weaker comparison than it should be. The four abilities match it. So does what was left alone: the outcome already in the catalog is untouched, and no later path was started. The differences:

1. **The rule for finishing a review changed.** It now counts your recorded ruling on a last finding, once an independent reviewer has covered every requirement. You allowed this. It affects later orders too.
2. **The tool that tests our safety checks was repaired,** because this work's tests could not load in it.
3. **One planned check was not finished.** The order promised it at the start, and you waived it on 2026-12-29.
4. **gzkit stopped demanding that kind of check.** This was not part of the work as described. You approved the change, five files for it and the one rerun of the proofs on 2026-12-29. It affects every later order. The full test run after it showed only the eight failures known from before.

**Did the design change?** No. The part changed is the requirements catalog and its record. It follows the rule set before the work: every change goes on the record before the files change, and the lock is a command that refuses. Recording when a save finishes would change the design. That has not been done, and comes to you as its own question.

### The findings that do not block, with a recommendation for each

None is recommended for fixing before the sign-off. None does damage in normal use, and any code change puts the order's proofs out of date. *Save* means it stays on the list with a new due date; nothing is added to the follow-up order. Items 1 to 6 and 8 to 13 are past the date they were given.

| Item | What is wrong | Recommendation |
|---|---|---|
| 2 | Renewing an approval with a different specification document is refused | **Save, first in line:** the one you are likeliest to meet |
| 1 | An edit accepts blank or repeated content in some fields | Save |
| 3 | The number of a cancelled outcome might be used again (read in the code, not tried) | Save |
| 4 | Some older pages still describe the old rule for edits and proof | Save |
| 5, 8 | Three parts of editing and locking work but have no test | Save |
| 6 | A safety-check test could not load | Looks fixed by `75e9a3b3b`. Confirm, then clear |
| 7 | One safety-check test names a test that no longer exists | Save for the exit work |
| 9 | Two messages about a cancelled requirement contradict each other | Save |
| 10 | Finishing a save accepts a value of the wrong type, such as "1" for 1. The catalog check catches it | Accept |
| 11 | A deleted repair requirement that has a replacement cannot be restored by command | Save |
| 12 | A record is not restored while a package naming it has another fault. Fixing that fault first works | Accept |
| 13 | Two rare dead ends, after a deleted record or an unreadable file | Accept |
| 21, in place of 14 | The one-page drydock instructions must be replaced for normal service before the exit. The old files do not all return | Do at the exit. It blocks return to service, not this order |
| 15 | One refusal names the wrong command | Save |
| 16, 18 | Three manual pages leave out a new behavior | Save |
| 17, 20 | gzkit does not record when a save finishes | Decide with the design question. You have already accepted 20 |
| 19 | A closed package might read as open again after a correction (read in the code, not tried) | Save |

Item numbers are the `DSC-` numbers on the list of discrepancies.

The operator accepted these recommendations on 2026-12-29: "The recommendations are fine".
