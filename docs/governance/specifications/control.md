<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# Control

**Status: every part is ruled, 2027-01-01, and it is not yet in force.** Ruled does not mean built: each line says which. What is recorded while work runs: problems, changes, stops, reviews, trials, and the operator's decisions. [Common content, sources and how to read a field](README.md) apply to every record here. The names are defined in [the requirements model § 13](../ieee/requirements-model.md#13-the-taxonomy-the-one-home).

[GitHub issue](#github-issue) · [Revision](#revision) · [Stop](#stop) · [Tag-out line](#tag-out-line) · [Maintenance record entry](#maintenance-record-entry) · [Dispatch](#dispatch) · [Review](#review) · [Final inspection](#final-inspection) · [Trial](#trial) · [Trial result](#trial-result) · [Proof](#proof) · [Departure](#departure) · [Alteration](#alteration) · [Risk](#risk) · [Gate 5 decision](#gate-5-decision) · [Receipt](#receipt) · [Ruling](#ruling) · [Glossary term](#glossary-term) · [Insight](#insight) · [Measure](#measure) · [Maintenance session](#maintenance-session) · [Contract amendment](#contract-amendment) · [Ledger correction](#ledger-correction) · [Control list entry](#control-list-entry) · [Position](#position) · [Catalog edit](#catalog-edit) · [Ledger event](#ledger-event)

## GitHub issue

Something observed to be wrong, as the person who saw it reports it.

- **In the standards:** Problem report (15289 10.37, 14764 3.1.11); incident report (29119-3 8.11). **Kind:** report.
- **Id:** the GitHub issue number. **Kept in:** GitHub.
- **States:** worked out, never stored: `recorded` while it has no class, `classified` once it has one, `resolved` once a commit for it lands, `closed` with the review on record.
- **Approved by:** none to raise one.
- **Ends when:** every fix answering it holds; or it is a duplicate, replaced, withdrawn, or will not be fixed, with the reason.
- **Linked to:** carried by one repair package; answered by fixes.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `reported` | when, and by whom | text | yes | 29119-3 8.11 | built |
| `context` | what was being done, on which system, and the versions of gzkit and Python | text | yes | 29119-3 8.11 | built |
| `expected` | what should have happened | text | yes | 15289 10.37 | built |
| `actual` | what happened, and the steps that repeat it | text | yes | 29119-3 8.11 | built |
| `class` | what is wrong: gzkit's behavior, the way work was done, or a record: `behavior`, `process`, `life-cycle-data` | choice | at `classified` | ours | **ruled, not built** |
| `found` | how it came to light: `reported`, `found-in-work`, `left-broken`, `inspector-rejection`, `check-finding`, `eval-feedback` | choice | at `classified` | ours | **ruled, not built** |
| `intent` | the approved statement it falls short of: a requirement, a decision, a ruling or a rule | text | at `classified` | ours | **ruled, not built** |
| `mechanism` | the one cause it is about. Every place that cause reaches is fixed under this issue; a second cause is a second issue | text | at `classified` | ours | **ruled, not built** |
| `origin` | the change or issue that caused it, by id, or that it is not known | text | at `classified` | ours | **ruled, not built** |
| `impact` | what it does to whoever meets it, and could do if left | text | yes | 29119-3 8.11.6 | **ruled, not built** |
| `severity` | how bad this failure is, in the same four words as the integrity levels: `negligible`, `marginal`, `critical`, `catastrophic` | choice | at `classified` | 29119-3 8.11.6; 1012 12.8.2 | **ruled, not built** |
| `risks` | risks it adds or changes, by id | list | or *none* | 29119-3 8.11.8 | **ruled, not built** |
| `cause` | the root cause, once known | text | at `resolved` | 15289 10.37 | **ruled, not built** |
| `similar` | earlier problems like it | list | may be empty | 15289 10.37 | **ruled, not built** |
| `workaround` | a temporary way round, and when it goes away | text | when there is one | 14764 6.1.6 | **ruled, not built** |
| `hold` | whether it holds the return to service, or is due by a named event: `blocks-return-to-service`, `due-by-event` | choice | while a return to service package carries it | ours | **ruled, not built** |
| `due_by` | the event it is due by | text | when due by one | ours | **ruled, not built** |
| `corrective_action` | what stops it happening again, and how it will be known that it worked | text | at `closed`, when it held the return to service or had happened before | 15289 9.3 | **ruled, not built** |
| `closing` | each fix that answered it, how its order closed, the commit, and the reviewer who confirmed it | list | at `closed` | 15289 10.37 | **ruled, not built** |
| `ended_as` | how it ended: `fixed`, `duplicate`, `superseded`, `withdrawn`, `wont-fix` | choice | at `closed` | ours | **ruled, not built** |

**How bad it is, and not how soon** (operator, 2027-01-01: *"i select A"*, once IEEE 1012 and 29119-3 were weighed; this replaces the ruling of 2026-11-25 against a grade). The agent proposes `severity` when the issue is classified, with the harm in words in `impact` beside it, and the operator may change it. It is one of the [four levels](standing-rules.md#how-hard-to-check). The repair is checked at the issue's level or that of the parts it touches, whichever is higher. An issue graded above its part's level suggests the part is placed too low. Priority, which 29119-3 8.11.7 also asks for, is still not stored: triage reads urgency afresh each time, and what holds a return to service is `hold`. `class` and `found` are ruled as labels on the issue. The cause is not asked for when it is reported, since it is rarely known then. It was called a *problem report* here until 2027-01-01; there is no second document. Each fix also states its own cause, since one issue can have several.

**A discrepancy is a GitHub issue** (operator, 2026-11-25: *"A: GHI is its record"*), however it was found. The list of discrepancies is a view of the open issues. The separate `DSC-` record is retired by that ruling. It is still what the code writes, and the lines already on the ledger stay there.

**Whether it is a security matter is read from the files changed,** never from a label (operator, 2026-11-25). A group of issues with a shared pattern is a *family*, which is a reading and is not stored.

**Whether a lasting fix worked** (operator, 2027-01-01: *"yes, approve"*; not built). `corrective_action` says how that will be known, and [the sweep](standing-rules.md#when-work-is-checked) answers: it did, it did not, or too soon. For a fault found after Gate 5, it also says which check should have caught it (1012 7.1, 9.13; 730 5.4.5.3).

## Revision

An approved change to a package or an order.

- **In the standards:** Change to a baseline (29148 6.6.2); change request and its decision (15289 10.6, 9.3). **Kind:** request and record.
- **Id:** its ledger event. **Kept in:** the ledger.
- **States:** requested, then approved or refused.
- **Approved by:** operator, or the coordinator for pen and ink.
- **Ends when:** on the decision.
- **Linked to:** changes one package or order.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `subject` | the package or order changed | id | yes | 15289 7.7 | ruled, built |
| `rung` | how big a change it is: `pen_and_ink`, `revision`, `attachment`, `supplement` | choice | yes | ours | ruled, built, as named here; built under the name `change_order`, with two more that are not rungs |
| `change` | what changes | text | yes | 15289 10.6 | ruled, built |
| `work_stopped` | that work stopped when the need was found | yes/no | on a `revision` | 29119-3 7.2.7.14 | ruled, built |
| `adds_files` | files it adds to what the package may change | list | may be empty | 14764 6.2.7 | ruled, built |
| `answers_stop` | the stop it answers | id | when it answers one | ours | ruled, built |
| `supplement` | the package it opens | id | on a supplement | ours | ruled, built |
| `superseded` | what it said before | text | yes | 29148 6.6.2 | ruled, built |
| `reason` | why | text | yes | 29148 6.6.2 | **ruled, not built** |
| `impact` | what else it affects, and which proofs and trials must run again | text | yes | 29148 6.6.2 | **ruled, not built** |
| `outcome` | approved or refused; a refused request is kept too | choice | yes | 15288 6.3.5.3 | **ruled, not built** |
| `emergency` | that the work could not wait, and why | text | when it could not | 15289 10.6 | **ruled, not built** |
| `approver` | the operator, or the coordinator for pen and ink | choice | yes | 29148 6.6.2 | ruled, built |
| `words` | the operator's words | text | when the operator approves | 29148 6.6.2 | ruled, built |
| `session` | the maintenance session, which is the coordinator's mark; the operator's words take its place on the other rungs | id | on pen and ink only | ours | ruled, built |

Built for packages alone. **An order may be revised while it is being built** (operator, 2027-01-01): its goal, scope, trials and stops, on the operator's words. Its requirements stay fixed; a new one waits for a new order. A change is to the plan, while the work is open. It needs no emergency. After release, a broken promise is a repair and anything else is new work.

## Stop

Work halted until someone named answers.

- **In the standards:** Suspension and resumption criteria, with who has the authority (29119-3 7.2.7.14). **Kind:** record.
- **Id:** its ledger event. **Kept in:** the ledger.
- **States:** standing, then lifted.
- **Approved by:** none to raise one.
- **Ends when:** the resolver's answer, or the operator's lift.
- **Linked to:** holds an order, a surface or a package.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `holds_on` | what it stops: the order, the surface, or the package | id | yes | 29119-3 7.2.7.14 | ruled, built |
| `trigger` | what stopped it: `unclear-procedure`, `rework`, `tag-discrepancy`, `surveillance-hold`, `out-of-specification`, `destructive`, `scope-change`, `inspector-deficiency`, `operator-decision`, `order-stop` | choice | yes | 29119-3 7.2.7.14 | ruled, built, `order-stop` is **not built** |
| `reason` | what happened | text | yes | ours | ruled, built |
| `reach` | the order, the surface or the whole package | choice | yes | ours | ruled, built |
| `resolver` | who must answer: `coordinator`, `operator`, `inspector` | choice | yes | 29119-3 7.2.7.14 | ruled, built |
| `next_action` | what is being asked of them | text | yes | ours | ruled, built |
| `answer` | how it was answered, from a closed list; the table below says which each trigger allows: `pen-and-ink`, `escalate`, `remedy-authorized`, `rework-done`, `tag-corrected`, `change-order`, `accepted-departure`, `operator-ruling`, `surveillance-resolved`, `buy-back` | choice | to lift it | 29119-3 7.2.7.14 | ruled, built |
| `evidence` | what shows it: a commit, entries, tags, a departure, a revision or a review | list | when the answer cites any | ours | ruled, built |
| `answered_by` | the mark of who answered: `g0`, the coordinator's session or the inspector's dispatch | id | with an answer or a lift | 29119-3 7.2.7.14 | ruled, built |
| `lift` | that the operator lifted it without an answer | yes/no | when lifted | 29119-3 7.2.7.14 | ruled, built |
| `words` | the operator's words | text | at a lift, or when they answer | 15289 9.2 | ruled, built |
| `exit` | how reworked work goes on, when the rework limit is reached: `reopen`, `departure`, `hold` or `terminate` | choice | when the rework limit is reached | ours | ruled, built |

Who answers, how far it reaches and which answers it takes follow from the trigger:

| Trigger | Holds | Answered by | Answers |
|---|---|---|---|
| `unclear-procedure` | the order | coordinator | `pen-and-ink`, `escalate` |
| `rework` | the order | coordinator | `remedy-authorized`, `rework-done` |
| `tag-discrepancy` | the surface | coordinator | `remedy-authorized`, `tag-corrected` |
| `surveillance-hold` | the surface | coordinator | `surveillance-resolved` |
| `out-of-specification` | the order | operator | `change-order`, `accepted-departure` |
| `destructive` | the order | operator | `operator-ruling` |
| `scope-change` | the package | operator | `change-order` |
| `inspector-deficiency` | the order | inspector | `buy-back` |
| `operator-decision` | the order, or the package when no order is named | operator | `operator-ruling` |
| `order-stop` | the order | operator | `operator-ruling` |

`pen-and-ink` cites a commit, `rework-done` entries, `tag-corrected` tag events, `change-order` a revision, `accepted-departure` a departure and `buy-back` a review. The rest cite nothing. `escalate` and `remedy-authorized` clear nothing: the stop still stands. An unclear procedure that was escalated is then answered by the operator, with `pen-and-ink` or `change-order`. The operator may lift any stop; a lift is not an answer. `surveillance-resolved` is refused until the surveillant's position is built. `order-stop` is one of the order's own `stops`, reached (operator, 2027-01-01); it is not built. The standard cited stops testing; using it for all work is an analogy.

**The rework limit** is two repair cycles on a requirement. The count follows the requirement, whatever its wording and whichever order or package it moves to; only a new requirement that replaces it starts clean (operator, 2026-10-31 and 11-04). At the limit there is no further cycle, only one of the four exits.

## Tag-out line

One thing switched off for a repair, and how it comes back.

- **In the standards:** None. Nearest: special conditions during maintenance (15289 10.31). The Navy's tag-out is its source. **Kind:** record.
- **Id:** `TAG-nnnn-<slug>`. **Kept in:** the ledger.
- **States:** issued, hung, clearance authorized, cleared.
- **Approved by:** coordinator issues it and authorizes its clearing.
- **Ends when:** cleared by someone other than who hung it.
- **Linked to:** hung by one order; one open tag for each surface.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `id` | its id | id | yes | ours | ruled, built |
| `class` | Danger, or Caution | choice | yes | ours | ruled, built |
| `surface` | what is switched off: a validator, a check, a hook or a path | id | yes | ours | ruled, built |
| `position` | off, advisory or recording | choice | yes | ours | ruled, built |
| `hazard` | what could go wrong while it is off | text | yes | ours | ruled, built |
| `removal_procedure` | how to restore it and test that it works | text | yes | ours | ruled, built |
| `source` | what it was hung for: `order-work`, `standard-disconnect`, `mel-bypass`, `surveillant-stop` | choice | yes | ours | ruled, built |
| `check_level` | C or D | choice | yes | ours | ruled, built |
| `order` | the order that hung it | id | yes | ours | ruled, built |
| `position_found` | the position it was found in when cleared: `off`, `advisory`, `recording`, `on` | choice | at clearing | ours | ruled, built |
| `hung_by` | the dispatch that switched it off | id | once hung | ours | ruled, built |
| `issued_by_session` | the session that ordered it | id | once hung | ours | ruled, built |
| `session` | the maintenance session it belongs to | id | yes | ours | ruled, built |
| `authorization` | who allowed it back on, and that the work and its hanging dispatch were over | group | before clearing | ours | ruled, built |
| `cleared_by` | the dispatch that switched it back on | id | at clearing | ours | ruled, built |

The best-specified record gzkit has: every field is ruled and built. The model for the rest.

## Maintenance record entry

What was done, by whom, and what was measured before and after.

- **In the standards:** Maintenance record (15289 9.3); maintenance results (14764 6.1.9). **Kind:** record.
- **Id:** `ENT-nnnn-<slug>`. **Kept in:** the ledger.
- **States:** none; it is a record of an event.
- **Approved by:** operator, by the order's Gate 5.
- **Ends when:** signed by its order's Gate 5.
- **Linked to:** one for each task.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `id` | its id | id | yes | 15289 9.2 | ruled, built |
| `task` | the one task it records | id | yes | 15289 9.3 | **ruled, not built** |
| `description` | what was done | text | yes | 15289 9.3 | ruled, built |
| `before` | the state measured before | text | yes | ours | ruled, built |
| `after` | the state measured after | text | yes | ours | ruled, built |
| `witness` | how that is known | text | yes | ours | ruled, built |
| `dispatch` | who did it | id | yes | 15289 9.3 | ruled, built |
| `order` | the order it was done under | id | yes | 15289 9.3 | ruled, built |
| `discrepancies` | the discrepancies it answers, each a GitHub issue | list | may be empty | 15289 9.3 | ruled, built |
| `session` | the maintenance session it was done in | id | while out of service | ours | ruled, built |

## Dispatch

A job handed to an agent, and what came back.

- **In the standards:** None as a record. Nearest: planning a review (42020 9.4.1). **Kind:** request.
- **Id:** `D-<16 hex>`. **Kept in:** the ledger.
- **States:** booked, claimed, ended or voided.
- **Approved by:** coordinator; the runtime for an inspector; the operator alone for a surveillant.
- **Ends when:** it ends, or is voided with a reason.
- **Linked to:** does one job for one order.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `id` | its id, minted at random | id | yes | 15289 9.2 | ruled, built |
| `role` | the position it fills | choice | yes | ours | ruled, built |
| `model` | the model used | text | yes | ours | ruled, built |
| `effort` | how hard the model was set to think | text | yes | ours | **ruled, not built** |
| `persona` | the persona that fills the role | choice | yes | ours | **ruled, not built** |
| `intended_root` | the working folder it was given | text | when isolated | ours | ruled, built |
| `agent` | the agent that claimed it | id | once claimed | ours | ruled, built |
| `order` | the order it works for | id | yes | ours | ruled, built |
| `subject` | the requirement, order or inspection point | id | yes | 42020 9.4.1 | ruled, built |
| `job` | what it is to do and decide | text | yes | 42020 9.4.1 | **ruled, not built** |
| `limits` | what it must not touch, and when to stop | list | or *none* | 42020 9.4.1 | **ruled, not built** |
| `inputs` | what it is given to read | list | or *none* | ours | **ruled, not built** |
| `report` | what it did, found and did not finish | text | at its end | 42020 9.4.10 | **ruled, not built** |
| `reason` | why it was voided, or why one agent works alone | text | when voided, or alone | ours | ruled, built |
| `landed` | the commits and requirements it is to inspect, on work already landed | group | on landed work | ours | ruled, built |

An inspector's brief is written by the runtime. The others are not recorded today.

## Review

An independent judgment of work against its requirements.

- **In the standards:** Review minutes (15289 10.50); evaluation report (15289 10.17, 42030 8.3.1). **Kind:** report.
- **Id:** its receipt's digest. **Kept in:** the ledger.
- **States:** none; it is a record of an event.
- **Approved by:** none; it is the reviewer's own.
- **Ends when:** the operator may end a review by accepting its findings.
- **Linked to:** judges one order.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `order` | the order it judges | id | yes | 15289 10.50 | ruled, built |
| `stage` | what it looks for: `requirements`, `spec`, `quality`, `adversarial`, `inspection` | choice | yes | ours | ruled, built, `requirements`, the review before the freeze, is **not built** |
| `reviewer` | the reviewer's name | id | yes | 15289 10.17 | ruled, built |
| `dispatch` | the dispatch the reviewer came from | id | yes, except a review by the operator | 15289 10.17 | ruled, built, today only when its import names one |
| `independence` | how far the reviewer is from the work: another agent, another model, or another vendor; worked out by `gz` from the two dispatches | choice | yes | 15289 10.69, 10.72 | **ruled, not built** |
| `check_tier` | second person, or inspection; read from the reviewer's dispatch, never typed: `second-person`, `inspection` | choice | yes | 15289 10.17 | ruled, built |
| `subject` | the exact state of the work it judged | list | yes | 42030 8.3.1 | built |
| `replay` | what the reviewer ran again | list | may be empty | 42030 8.3.2 | built |
| `judged` | each requirement it covers; none on an inspection | list | yes, except an inspection | 42030 8.3.1 | ruled, built |
| `coverage` | for each requirement: whether the work meets it, how good it is, and how the reviewer tried to break it | list | on the closing review | 42030 8.3.1 | ruled, built |
| `grounds` | the passages that support it, word for word | list | may be empty | 15026-2 5.3.2 | built |
| `accepted_proofs` | the proofs it accepts. This is what approves a proof; the verdict does not | list | may be empty | 15026-2 5.3.2 | ruled, built |
| `findings` | each fault, the requirement it breaks and how it happens | list | may be empty | 15289 10.50 | ruled, built |
| `closures` | each earlier finding now settled, and the proof | list | may be empty | 15289 10.50 | ruled, built |
| `not_covered` | what was not looked at | list | or *none* | 42030 8.3.2 | built |
| `verdict` | accepted, or refuted | choice | yes | 15289 10.17 | ruled, built |
| `means` | whether the model and the effort used were up to the work | text | yes | ours | **ruled, not built** |
| `point` | the inspection point it signs: a hanging, a clearing, a control shown working again, or the final inspection | id | on an inspection | 15289 10.17 | ruled, built |
| `buy_back` | each discrepancy, a GitHub issue, it accepts as repaired, with cause and corrective action | list | on an inspection, may be empty | 15289 9.3 | ruled, built |
| `stop` | a stop the inspector asks for | group | on an inspection, when needed | 29119-3 7.2.7.14 | ruled, built |
| `fallback` | why a weaker kind of reviewer was used | text | when one was | 15289 10.69 | built |
| `words` | the operator's words, when they judge it themselves | text | on a review by the operator | 15289 9.2 | ruled, built |
| `receipt` | the recorded run it came from | id | yes | 15026-2 5.3.2 | ruled, built |

The review of the requirements before the freeze is not yet one of these: the freeze holds only its receipt. It becomes one, with the stage `requirements` and the set judged as a whole (operator, 2027-01-01; not built). `gz` already refuses a reviewer whose name is the builder's. **Ruled, not built** (operator, 2027-01-01): it compares their dispatches, which a name cannot dodge, and records what kind of independence the reviewer had. An inspection is this same record, with the stage `inspection`, a `point`, and no requirements.

**What the first review covers** (operator, 2027-01-01: *"yes, approve"*; not built). The trials, scope and assumptions of the order as well as its requirements (1012 9.3, 730 5.4.1.3). It also says whether the order was given the right [level](standing-rules.md#how-hard-to-check), since the agent that will do the work picks it. A level too low is a finding (1012 9.13).

**What the closing review adds** (operator, 2027-01-01: *"yes, approve"*; not built). It names any behavior the work added that no requirement asked for, or says *none* (1012 9.7).

**A review starts clean** (operator, 2027-01-01: *"yes, approve"*; not built). The reviewer reads the requirements and the code before the builder's account, so as not to repeat the builder's mistake (1012 Annex C).

**The closing review checks the manual** (operator, 2027-01-01: *"yes, approve all five"*; not built). It says whether the manual still describes what the command now does (730 5.4.2.3).

**The final review of a work order is done by Codex** (operator, 2027-01-01: *"A"*; not built for orders). It is the pipeline's own independent review, by a different company than the builder's. It comes after the pipeline's two reviews of each task, for its requirements and its quality, which [stay](moves-and-roles.md#the-work-order-pipeline). If Codex cannot be reached, a fresh Claude does it, and the Gate 5 page says so and why. A repair may use either. This joins two earlier rulings: a reviewer from another company for new feature work (August 2026: *"yes, absolutely yes"*), and one reviewer at the end (2026-12-23, for the drydock).

## Final inspection

The last check before the operator decides: the record is whole, and the work matches it.

- **In the standards:** Functional and physical evaluation (15289 10.17); audits as required (14764 6.2.10). **Kind:** report.
- **Id:** `<order-id>/final`. **Kept in:** the ledger.
- **States:** owed, then signed by an accepted inspection with no finding; owed again after a tag moves or the order is sent back.
- **Approved by:** none; it is the inspector's own.
- **Ends when:** a signature with no finding.
- **Linked to:** one for each order.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `order` | the order inspected | id | yes | 15289 10.17 | ruled, built |
| `inspection` | the review record that holds the inspector, the findings and the verdict | id | yes | 15289 10.17 | ruled, built |
| `record_complete` | whether the order's record is complete, item by item | list | yes | 15289 10.17 | **ruled, not built** |
| `requirements_met` | whether each requirement has a current proof, and its trials passed on the final code; filled in by `gz` when the order is marked ready | list | yes | 15289 10.17 | **ruled, not built** |
| `matches_record` | whether the files changed are the files allowed, and each change has a task; filled in by `gz` when the order is marked ready | list | yes | 15289 10.17 | **ruled, not built** |
| `tags_cleared` | whether everything switched off is back on | list | yes, or *none hung* | ours | **ruled, not built** |

The inspector is ruled to check that the record is complete, the tags cleared and the surfaces restored (K14). Nothing records what they found on each, only the verdict. The four answers are now written down (operator, 2027-01-01; not built). **What makes a record complete:** the four parts, the approved fix, a task for each commit, an entry for each task, a proof and trial result for each requirement, the closing review, and every stop and discrepancy answered.

## Trial

The order's own demonstration, in a real setting, that the work is done.

- **In the standards:** Test case and its result (29119-3 8.3.3, 8.9); acceptance procedure (15289 10.61). **Kind:** procedure.
- **Id:** `TRL-nnnn-<slug>`. **Kept in:** written out inside its order; each result on the ledger.
- **States:** planned, then a result for each place: `passed`, `failed` or `blocked`.
- **Approved by:** operator, with its order.
- **Ends when:** every place passed on the final code.
- **Linked to:** shows criteria of an order's requirements.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `id` | its id | id | yes | 29119-3 8.3.3 | **ruled, not built** |
| `objective` | what it sets out to show, as a title | text | yes | 29119-3 8.3.3 | **ruled, not built** |
| `shows` | the requirements it demonstrates, by id; together an order's trials show every case of each | list | yes | 29119-3 8.3.3 | **ruled, not built**, in this form; that trials show the work is done is ruled |
| `given` | the starting conditions | text | yes | 29119-3 8.3.3 | **ruled, not built** |
| `do` | what is done, as a person would do it | text | yes | 29119-3 8.3.3 | **ruled, not built** |
| `expect` | what must be seen | text | yes | 29119-3 8.3.3 | **ruled, not built** |
| `where` | each system, with its versions | list | yes | 29119-3 7.2.7.11 | **ruled, not built** |

**One home:** the order (operator, 2027-01-01). The package's *test and inspection* section keeps only a trial of the package as a whole.

**Something going wrong** (operator, 2027-01-01: *"yes, approve"*; not built). For critical and catastrophic work, at least one trial is of bad input, an interruption or a refusal (1012 6.3, Annex A).

**A trial that changed runs again** (operator, 2027-01-01: *"yes, approve"*; not built). An old pass does not count for a new trial (1012 12.8.3). **A trial starts from a fresh copy** (1012 6.3).

## Trial result

What one run of a trial showed, in one place.

- **In the standards:** Actual result and test result (29119-3 8.9); execution log (29119-3 8.10). **Kind:** record.
- **Id:** its ledger event. **Kept in:** the ledger.
- **States:** none; it is a record of an event.
- **Approved by:** none.
- **Ends when:** stale once the code it tried, or a version it ran on, changes.
- **Linked to:** belongs to one trial.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `trial` | the trial run | id | yes | 29119-3 8.10 | **ruled, not built** |
| `commit` | the exact code tried | id | yes | 15289 10.61 | **ruled, not built** |
| `where` | the system and the version of everything it depends on | text | yes | 15289 10.61 | **ruled, not built** |
| `saw` | what was seen, whether it passed or not | text | yes | 29119-3 8.9 | **ruled, not built** |
| `result` | `passed`, `failed`, or `blocked` when it could not be run | choice | yes | 29119-3 8.9 | **ruled, not built** |
| `by` | who ran it | id | yes | ours | **ruled, not built** |
| `receipt` | the recorded output | id | yes | 15289 9.3 | **ruled, not built** |

**A trial that cannot be run** is `blocked`, never passed. The operator then sends the order back, or records a departure naming the place not shown. **The builder does not run the trials** of its own work; another agent does, or the operator (both operator, 2027-01-01).

## Proof

The evidence that one requirement holds.

- **In the standards:** Evidence item (15026-2 5.3.2); verification record (15289 9.3). **Kind:** record.
- **Id:** its id on the ledger. **Kept in:** the ledger.
- **States:** current; or old, once its requirement changes.
- **Approved by:** a reviewer accepts or refuses it.
- **Ends when:** replaced by a later proof.
- **Linked to:** proves one requirement.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `requirement` | the requirement or fix it proves | id | yes | 29148 6.4.3.5 | ruled, built |
| `target` | which of the things a quality requirement applies to this proves it for | text | when it applies to more than one | ours | **ruled, not built** |
| `commit` | the exact code proved | id | yes | 15289 10.61 | ruled, built |
| `what_ran` | the tests or the demonstration | list | yes | 15026-2 5.3.2 | ruled, built |
| `result` | whether it holds: `SATISFIED`, `UNSATISFIED`, `UNKNOWN` | choice | yes | 15289 9.3 | ruled, built |
| `receipt` | the recorded output, by receipt id | id | yes | 15026-2 5.3.2 | ruled, built |
| `scope` | what it speaks for: which cases, systems and versions | text | yes | 15026-2 5.3.2 | **ruled, not built** |
| `doubt` | what makes it less than certain | text | or *none* | 15026-2 5.3.2 | **ruled, not built** |
| `assumes` | what it takes to be true | list | may be empty | 15026-2 5.3.2 | **ruled, not built** |

**Two kinds exist today and are not one record** (contract line 3111): the proof kept for acceptance, which pins a fingerprint of what ran, and the proof on the ledger, which names a commit. This page specifies the one they are to become. A proof grows old only when its requirement changes, never because the code did (operator, 2026-12-29 and 2027-01-01). The acceptance code ignores changed code, as ruled, but it checks a proof against its whole order, so a change to one requirement ages every proof in the order (DSC-0025). Showing that the final code works is the job of the trials.

## Departure

A shortfall from the specification that the operator accepts.

- **In the standards:** Request for variance (15288 6.3.5.3). **Kind:** request and record.
- **Id:** its id in the package. **Kept in:** the package, with the operator's words on the ledger.
- **States:** open, then cleared, or permanent.
- **Approved by:** operator alone.
- **Ends when:** its event comes and the shortfall is made good.
- **Linked to:** on one package, and one requirement.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `id` | its id | id | yes | 15289 9.2 | ruled, built |
| `description` | what will not be met | text | yes | 15288 6.3.5.3 | ruled, built |
| `requirement` | the requirement it falls short of, when there is one | id | when it falls short of one | 15288 6.3.5.3 | ruled, built |
| `form` | a deviation before the work, or a waiver after it | choice | yes | 15288 6.3.5.3 | ruled, built |
| `reason` | why it is accepted | text | yes | 15288 6.3.5.3 | **ruled, not built** |
| `effect` | what a user loses by it | text | yes | 15288 6.3.5.3 | **ruled, not built** |
| `duration` | temporary, or permanent | choice | yes | ours | ruled, built |
| `clear_by` | the event that ends it | text | when temporary | ours | ruled, built |
| `words` | the operator's words accepting it | text | yes | 15288 6.3.5.3 | ruled, built |

## Alteration

A planned change of shape, approved before the work and accounted for after it.

- **In the standards:** Modification to an element of the system (14764 6.2.7). **Kind:** plan.
- **Id:** its id in the package. **Kept in:** the package.
- **States:** planned, then accounted for.
- **Approved by:** operator, with its package.
- **Ends when:** the package closes with it accounted for.
- **Linked to:** on one package; approved into an order at its freeze.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `id` | its id | id | yes | 15289 9.2 | ruled, built |
| `description` | what will change | text | yes | 14764 6.2.7 | ruled, built |
| `configuration_change` | how it was accounted for: `reconnected`, `replaced`, `retired` | choice | yes | 14764 6.2.7 | ruled, built |

## Risk

Something that could go wrong, where it was found, and what answers it.

- **In the standards:** Risk record (15289 9.3); risk profile (16085 6.4.3.3). **Kind:** record.
- **Id:** `RSK-nnnn-<slug>`. **Kept in:** the ledger.
- **States:** worked out, never stored: `open` while nothing answers it; `answered` while what answers it stands; `accepted` by a Gate 5; `ended` once it can no longer happen. One whose answer is retired is open again.
- **Approved by:** none to raise one; the operator alone accepts one.
- **Ends when:** it can no longer happen; one that comes true becomes a GitHub issue.
- **Linked to:** found in one piece of work; answered by controls, decisions or requirements, which do not name it back.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `id` | its id | id | yes | 15289 9.2 | **ruled, not built** |
| `risk` | what could go wrong | text | yes | 16085 6.4.3.3 | **ruled, not built** |
| `effect` | what that would do | text | yes | 16085 6.4.3.3 | **ruled, not built** |
| `severity` | how bad it would be, in the same four words as the integrity levels: `negligible`, `marginal`, `critical`, `catastrophic` | choice | yes | 16085 6.4.3.3 | **ruled, not built** |
| `type` | what would be harmed most: `record`, `user-work`, `secret`, `authority` | choice | yes | 15289 10.52 | **ruled, not built** |
| `found_in` | every place it was found: an order, a package, a release, a decision or a GitHub issue | list | yes | 15289 9.3 | **ruled, not built** |
| `answered_by` | the controls, decisions or requirements that answer it, by id | list | when something does | 16085 6.4.3.3 | **ruled, not built** |
| `accepted_at` | the order whose Gate 5 accepted it, when nothing answers it | id | once accepted | 16085 6.4.5.4 | **ruled, not built** |

Ruled 2027-01-01 (operator: *"yes, add the risk record in that form"*), and not built. The types, ruled the same day (operator: *"do this: I recommend starting with the four. Adding a type later takes only a ruling from you."*):

| Type | What is harmed |
|---|---|
| `record` | what gzkit says happened is wrong or lost |
| `user-work` | someone's work is broken, lost or blocked |
| `secret` | something private gets out |
| `authority` | something is decided that was the operator's to decide |

A risk gets one type. Another is added only by a ruling. RM 350 says *no scored register*. Risks now have a register, and no number is kept on any of them.

**How bad, and not how likely** (operator, 2027-01-01: *"A"*, chosen over scoring both and over words alone). `severity` is one of the [four levels](standing-rules.md#how-hard-to-check), so the Gate 5 page can show the worst first. IEEE 1012 and 16085 also ask how likely a risk is. That would be an agent's guess that looks like a measurement, so it is not stored. Likelihood comes from evidence instead: a part with [three failures of one kind](standing-rules.md#when-a-part-keeps-going-wrong) on record is brought to the operator.

**The risk is the reason; what answers it is what gets tested.** A control has its self-test, a requirement its proof, and a decision its follow-up. So the risk itself is not measured or watched. That leaves three questions the record can answer: why does this control exist, which risks does nothing answer, and which types keep coming back?

**Left out on purpose:** likelihood and limits, which 16085 6.4.3.3 and 15289 9.3 list. gzkit has no honest way to measure them. 16085 6.4.5.4 asks for a risk accepted above a limit to be watched; gzkit sets no limits, and an accepted risk that nothing answers is not watched.

## Gate 5 decision

The operator's decision on an order. Only their own words make one.

- **In the standards:** Decision record (15289 9.3); acceptance report (15289 10.3); decision gate (24748-1 4.3.2). **Kind:** record.
- **Id:** its ledger event. **Kept in:** the ledger.
- **States:** none; it is a record of an event.
- **Approved by:** operator alone.
- **Ends when:** it is never undone; a later fault is a new GitHub issue.
- **Linked to:** decides one order.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `order` | the order decided | id | yes | 15289 10.3 | ruled, built |
| `decision` | proceed, continue, redirect, pause or terminate | choice | yes | 24748-1 4.3.2 | ruled, built |
| `words` | the operator's words, verbatim | text | yes | 15289 10.3 | ruled, built |
| `attestor` | `g0` | id | yes | 15289 10.3 | ruled, built |
| `shown` | the page the operator was given, below. Its results are pulled by `gz` from receipts; an agent may explain them beside it, and writes none of them | id | yes | ours | **ruled, not built** |
| `to_try` | one thing for the operator to run, in plain steps | text | proceed, when there is something to try | 730 5.4.3.3 | **ruled, not built** |
| `tried` | what the operator ran and saw, in their own words | text | with `to_try`, before *proceed* | 15289 10.3 | **ruled, not built** |
| `nothing_to_try` | why there is nothing to run, such as a change only inside the code | text | proceed, when `to_try` is empty | ours | **ruled, not built** |
| `evidence` | what justifies it | text | yes | 15289 9.3 | ruled, built |
| `residual_risk` | what could still go wrong, in one line; once risk records exist, their ids | text | proceed, or *none* | 15289 9.3 | ruled, built |
| `unfinished` | what is not done | text | continue | 15289 10.3 | ruled, built |
| `superseded_by` | the order that replaces this one; a repair order may name a work order | id | redirect | ours | ruled, built |
| `revisit_condition` | when to come back to it, and who holds it until then | text | pause | ours | ruled, built |
| `landed_commits` | the commits that did the work, when an order opened on finished work is closed | list | proceed on landed work | 15289 9.3 | ruled, built |
| `landed_requirements` | the requirements those commits satisfy | list | proceed on landed work | 15289 9.3 | ruled, built |

**No agent writes the evidence the operator judges** (operator, 2026-09-02). **What the operator is shown:** what gzkit can do now; one thing to try, in plain steps; each trial, each place and its result; what was met, partly met and not met; what could break; what was accepted or saved for later; and what to look at first.

**The reviewer's own words** (operator, 2027-01-01: *"yes, approve all five"*; not built). What is still open, and what the reviewer could not check, reach the operator unedited. The agent's advice sits beside them (730 5.3.1.2, 5.3.6.1).

**It is the last of [the five gates](moves-and-roles.md#the-five-gates),** and its page shows the answers to the other four (operator, 2027-01-01; not built).

**The operator tries it before approving it** (operator, 2027-01-01: *"okay, A"*; not built). Where the work changes something they can use, the page gives one thing to run. What they ran and saw is recorded in their own words, and `gz` refuses a *proceed* without it. No agent fills it in. Where nothing can be run, the page says why, and they decide on the evidence. If what they see is wrong, the order goes back with *continue*. This carries out the meaning confirmed on 2026-12-16: work is complete when it is fulfilled, operated by the human and attested. A repair that closes on a reviewer is not affected.

## Receipt

The recorded output of one command, so that no one has to take a claim on trust.

- **In the standards:** Test result record (15289 9.3); test execution log (29119-3 8.10). **Kind:** record.
- **Id:** its run id. **Kept in:** `artifacts/receipts/`.
- **States:** none; it is a record of an event.
- **Approved by:** none; the runtime writes it.
- **Ends when:** never changed.
- **Linked to:** proofs, trial results, reviews and releases point to it.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `run_id` | its id | id | yes | 29119-3 8.10.2 | built |
| `step` | the command, and what it was run for | group | yes | 29119-3 8.10.4 | built |
| `exit_status` | the exit code; negative when the command was killed | integer | yes | 29119-3 8.9.3 | built |
| `outcome` | what it says about the run: it passed; it failed; it was not run; it ran and was only advisory; or it could not see what it checks. Only *passed* reads as passed: `passed`, `failed`, `not-run`, `advisory`, `not-observed` | choice | yes | 29119-3 8.9 | **ruled, not built** |
| `git` | the commit and branch, and whether files were changed but not committed | group | yes | 15289 10.61 | built |
| `when` | when it ran | text | yes | 29119-3 8.10.3 | built |
| `duration` | how long it took | number | yes | ours | built |
| `output` | the end of what it printed, and whether it was cut short; empty when it printed nothing | text | or empty | 29119-3 8.9.2 | built |
| `fingerprint` | a checksum of the recorded output, which shows if it was changed later | text | yes | 1012 12.8.5 | **ruled, not built** |
| `environment` | the system, and the versions of Python and Git | text | yes | 29119-3 7.2.7.11 | **ruled, not built** |

Nothing in a receipt says which system it ran on, so a proof from a Mac reads the same as one from Windows.

**Kept where it cannot be lost** (operator, 2027-01-01: *"yes, approve"*; not built). The output behind a proof or a trial goes into Git with its `fingerprint` (1012 12.8.5). Today it stays on the machine that made it, and 1,269 outputs that the ledger cites were not found.

## Ruling

A decision by the operator that is not about architecture.

- **In the standards:** Decision record (15289 9.3, 15288 6.3.3.3). **Kind:** record.
- **Id:** its time and words; a typed event is ruled. **Kept in:** `.gzkit/handoffs/rulings.jsonl`; the ledger, once built.
- **States:** in force, then replaced.
- **Approved by:** operator alone.
- **Ends when:** a later ruling replaces it; it is never deleted.
- **Linked to:** governs any record.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `when` | when it was made | text | yes | 15289 9.2 | built |
| `text` | what was decided | text | yes | 15289 9.3 | built |
| `kind` | a design decision, or a choice of what to work on and in what order: `design`, `work selection and priority` | choice | yes | 15288 6.3.3.3 | **ruled, not built** |
| `verbatim` | whether the text is the operator's own words | yes/no | yes | 15289 9.3 | **ruled, not built** |
| `words` | the operator's words, verbatim; kept today inside the text | text | yes | 15289 9.3 | built |
| `source` | where it was taken | id | yes | 15289 9.2 | built |
| `question` | what was asked | text | yes | 15288 6.3.3.3 | **ruled, not built** |
| `options` | the choices put, with the one recommended | list | may be empty | 15288 6.3.3.3 | **ruled, not built** |
| `second_opinion` | another reviewer's view of the choices, unedited, put beside them before the operator ruled | text | or *none* | ours | **ruled, not built** |
| `decides` | the record it decides | id | yes | ours | **ruled, not built** |
| `applies_at` | every place it governs, when it keeps, relaxes or moves a check | list | or *none* | ours | **ruled, not built** |
| `replaces` | the earlier ruling it reverses | id | when it reverses one | ours | **ruled, not built** |
| `outstanding` | what must be done because of it, and where that is tracked | list | or *none* | 15289 9.3 | **ruled, not built** |

A typed decision event on the ledger, holding `kind`, `verbatim`, `decides` and `replaces`, is ruled and commissioned, and not built (conceptual model, 2026-12-06). Until it is, over 3,000 rulings read as equally in force. `outstanding` is for the same reason: without it, nothing shows which rulings were never built. It, `question` and `options` are owed on each new ruling (operator, 2027-01-01).

**Every ruling goes on the ledger, the old ones too** (operator, 2026-12-06: *"b seems most prudent if the ledger is a source of truth"*). Each old one is booked with its source, its date, and whether the words are the operator's or a summary. Handoffs, package pages and research records then only show what the ledger holds. A replacement that points at nothing is refused. Nothing builds this yet.

## Glossary term

One word, and the one thing it means in this project.

- **In the standards:** Terms and definitions (15289 9.1; 24765). **Kind:** description.
- **Id:** the term. **Kept in:** `data/glossary.json`, shown as `GLOSSARY.md`.
- **States:** held, then ruled.
- **Approved by:** operator.
- **Ends when:** its name is retired.
- **Linked to:** every page uses it.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `term` | the word | id | yes | ours | **ruled, not built** |
| `meaning` | what it means here | text | yes | ours | **ruled, not built** |
| `standing` | ruled, or held until it is | text | yes | ours | **ruled, not built** |
| `rejected` | words not to use for it | list | may be empty | ours | **ruled, not built** |
| `retired` | names it had before | list | may be empty | ours | **ruled, not built** |
| `ruling` | the ruling that settled it | text | once ruled | ours | **ruled, not built** |

Ruled 2026-12-06 (operator: *"if we are serious about DDD, the this glossary is needed"*), and not built: the file does not exist. Changed only through `gz`. An adopting project gets gzkit's read-only, beside its own. Until it exists, the requirements model § 13 holds the words.

## Insight

Something learned, kept so that it is not learned twice.

- **In the standards:** Knowledge management record (15289 9.3). **Kind:** record.
- **Id:** its time. **Kept in:** `.gzkit/insights/agent-insights.jsonl`; a hash on the ledger.
- **States:** none.
- **Approved by:** none.
- **Ends when:** a later one replaces it.
- **Linked to:** three of one kind may become a rule (RM 345).

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `when` | when it was recorded | text | yes | 15289 9.2 | built |
| `type` | what kind of lesson: `defect`, `defect-resolution`, `improvement`, `discovery` | choice | yes | 15289 9.3 | built |
| `scope` | what it is about | text | yes | 15289 9.3 | built |
| `summary` | what was learned | text | yes | 15289 9.3 | built |
| `evidence` | what shows it | text | no | 15289 9.3 | built |
| `next_action` | what should be done about it | text | no | 15289 9.3 | built |
| `source` | whose words they are, the operator's or an agent's; on the ledger's pointer to it | choice | yes | 15289 9.2 | ruled, built |
| `supersedes` | the earlier one it replaces; on the ledger's pointer to it | id | when it replaces one | 15289 9.3 | ruled, built |
| `led_to` | the rule, fix or requirement that came of it, or why none did | text | once acted on | 15289 10.39 | **ruled, not built** |

## Measure

One number gzkit keeps, and the decision it is for.

- **In the standards:** Measure and its information need (15939 6.3.2.3, 6.3.2.4.3). **Kind:** specification.
- **Id:** its name. **Kept in:** `data/measures.json`.
- **States:** in use, then dropped.
- **Approved by:** operator.
- **Ends when:** its question no longer matters, or nothing was ever decided on it.
- **Linked to:** chores and releases read it.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `name` | its name | text | yes | 15939 6.3.2.4.3 | **ruled, not built** |
| `question` | the question it answers, and who asks it | text | yes | 15939 6.3.2.3 | **ruled, not built** |
| `definition` | how it is worked out, and its unit | text | yes | 15939 6.3.2.4.3 | **ruled, not built** |
| `source` | where the numbers come from, and how they are gathered | text | yes | 15939 6.3.2.4.3 | **ruled, not built** |
| `act_when` | the value that calls for a decision, and what that decision is | text | yes | 15288 6.3.7.3 | **ruled, not built** |
| `read_at` | when it is read: a release, the exit, or a chore's run | text | yes | 15939 6.3.3.3 | **ruled, not built** |
| `reading` | the last value, its date, and what was decided | group | once read | 15939 6.3.3.4 | **ruled, not built** |

**Ruled, not built** (operator, 2027-01-01). One that has decided nothing by the next release is put to the operator to drop. The first to keep: how many of the operator's acts each delivered outcome costs.

## Maintenance session

One opening of the out-of-service flag, and what is suspended while it is open.

- **In the standards:** Special requirements during maintenance (15289 10.31); temporary suspension (29119-3 7.2.7.14). **Kind:** record.
- **Id:** a random id. **Kept in:** the ledger, and `.gzkit/mx.json` while open.
- **States:** open, its lease renewed or expired by turns, then closed.
- **Approved by:** operator.
- **Ends when:** the operator's return-to-service words.
- **Linked to:** one for each return to service package; tags, entries and discrepancies name it.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `session_id` | its id | id | yes | 15289 9.2 | ruled, built |
| `reason` | why it was opened | text | yes | 15289 10.31 | ruled, built |
| `rts` | the return to service package it belongs to | id | yes | ours | ruled, built |
| `contract` | the contract in force, pinned by its hash; the hash moves with each [contract amendment](#contract-amendment) | id | for an incident | 15289 10.31 | ruled, built |
| `suspended` | what the contract switches off | text | for an incident | 29119-3 7.2.7.14 | ruled, built |
| `exit_conditions` | what must be true to leave | text | for an incident | 29119-3 7.2.7.14 | ruled, built |
| `lease` | how long it runs before the operator renews it | number | yes | ours | ruled, built |
| `attestor` | `g0` | id | yes | 15289 9.2 | ruled, built |
| `words` | the operator's words, opening and closing | text | yes | 15289 9.2 | ruled, built |

The lease's renewals and expiries, and a repair of its marker file, are events of their own on the ledger. The testing standard cited is an analogy: it suspends tests, and this suspends safeguards. **Out of service is one state** (operator, 2026-11-03: *"These are synonyms for sure, so option A"*), so a session has no mode or level. The code still stores one (GHI #1304). What differs is the reason: an incident has a contract, and a scheduled check has its check level, on the return to service package.

## Contract amendment

One approved change to the contract a period out of service runs under.

- **In the standards:** Contract change (15289 10.12). **Kind:** record.
- **Id:** its ledger event. **Kept in:** the ledger.
- **States:** none; it is a record of an event.
- **Approved by:** operator.
- **Ends when:** never changed.
- **Linked to:** one maintenance session.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `session_id` | the maintenance session | id | yes | ours | ruled, built |
| `contract` | the contract changed | id | yes | 15289 10.12 | ruled, built |
| `hash` | its fingerprint after the change | id | yes | 29148 6.6.2 | ruled, built |
| `previous_hash` | its fingerprint before | id | yes | 29148 6.6.2 | ruled, built |
| `suspended` | what it now switches off | text | yes | ours | ruled, built |
| `exit_conditions` | what must now be true to leave | text | yes | ours | ruled, built |
| `commit` | the commit that made it | id | when committed | 29148 6.6.2 | ruled, built |
| `words` | the operator's words allowing it | text | yes | 15289 9.2 | **ruled, not built** |

331 are on the ledger. None holds the operator's words, though the contract changes only on them. Each new one will; the old stay as they are (operator, 2027-01-01).

## Ledger correction

A note that an earlier event was wrong, or no longer applies. The event itself stays.

- **In the standards:** Change to a record, with its history (15289 7.8, 9.2). **Kind:** record.
- **Id:** its ledger event. **Kept in:** the ledger.
- **States:** none; it is a record of an event.
- **Approved by:** operator.
- **Ends when:** never changed.
- **Linked to:** corrects one ledger event.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `subject_event` | the kind of event corrected | id | yes | 15289 9.2 | ruled, built |
| `subject_id` | the record it was about | id | yes | 15289 9.2 | ruled, built |
| `subject_ts` | when it was written | text | yes | 15289 9.2 | ruled, built |
| `disposition` | that the event never counted, that it no longer does, or that an earlier correction was itself wrong: `void`, `discharged`, `reinstated` | choice | yes | 15289 9.2 | ruled, built |
| `cause` | what led to it: `agent-error`, `operator-error`, `runtime-error`, `condition-resolved` | choice | yes | 15289 9.3 | built |
| `reason` | why, in words | text | yes | 15289 9.3 | ruled, built |
| `attestor` | `g0` | id | yes | 15289 9.2 | ruled, built |

It decides whether an earlier freeze, approval or withdrawal still counts, so every reader of the ledger must read these first.

## Control list entry

One of gzkit's own checks: when it must work, and what to do while it does not.

- **In the standards:** Nearest: security and control operation in a plan (15289 10.24). The aviation Minimum Equipment List is its source. **Kind:** specification.
- **Id:** the control's name. **Kept in:** one list, derived from declarations beside each control.
- **States:** not accepted, then accepted.
- **Approved by:** the inspector, when it is at its role's default setting; the operator, when it is below it (RP-0013).
- **Ends when:** the operator retires it.
- **Linked to:** tags switch it off; an inspection accepts it back.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `control` | the check, guard or hook | id | yes | ours | **ruled, not built**, as one list; kept today as tables in package pages |
| `purpose` | what it protects, in the operator's words, and the doctrine or policy it serves. With no purpose it is not added | text | yes | ours | **ruled, not built** |
| `refuses` | what it refuses, and when it fires | text | yes | ours | **ruled, not built** |
| `role` | gate, safeguard, interlock, annunciator or monitor | choice | yes | ours | **ruled, not built** |
| `settings` | on, advisory or off, in each mode | group | yes | ours | **ruled, not built**, as one list; kept today as tables in package pages |
| `bypass` | how it is switched off safely, and recorded | text | yes | ours | **ruled, not built**, as one list; kept today as tables in package pages |
| `limitation` | what work is restricted while it is off | text | yes | ours | **ruled, not built**, as one list; kept today as prose in RP-0005 |
| `placard` | the notice shown to whoever meets it, end users of an adopting project included | text | yes | ours | **ruled, not built**, as one list; kept today as prose in RP-0005 |
| `restore_by` | the condition that brings it back, and the latest time | text | yes | ours | **ruled, not built**, as one list; kept today as prose in RP-0005 |
| `self_test` | how it is shown to work, and how often; the interval defaults by role and may be shortened freely | group | yes | ours | **ruled, not built**, as one list; kept today as tables in package pages |
| `accepted` | whether it has been shown to work and that was inspected; worked out, never set by hand | yes/no | yes | 15289 10.17 | **ruled, not built**, as one list; kept today as tables in package pages |

**Ruled, and built only in part:** RP-0012 holds entries as a table, and `gz` checks its `accepted` column; RP-0005 holds some in prose. The one list, and entries for the rest, are not built. A control not on the list may not be relaxed, and the five that protect Gate 5 may never be listed.

**Adding or removing one is the operator's** (2026-10-03, and 2026-12-22). A proposal says what it protects, what fault it answers and what it will wrongly refuse. Each removal is ruled one by one. **What a check reports** is one of the five outcomes on a [receipt](#receipt), in every mode; one that could not see what it checks counts as a failure at that check's own level (operator, 2026-11-22). **It drops to not accepted** when any fact in its entry stops being true, until it is inspected again (operator, 2026-10-31).

## Position

A role in the work: what it must do, and what it may do.

- **In the standards:** Responsibility and authority (15289 7.3, 15288 6.3.1.3). **Kind:** description.
- **Id:** its name. **Kept in:** the positions record, beside the glossary.
- **States:** none.
- **Approved by:** operator.
- **Ends when:** a ruling changes it.
- **Linked to:** dispatches name it.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `name` | the position: `operator`, `coordinator`, `orchestrating session`, `craftsman`, `reviewer`, `inspector`, `surveillant`, `crew` | choice | yes | 15289 7.3 | **ruled, not built** |
| `sub_positions` | its parts: repair and restoration for the craftsman, spec and quality for the reviewer | list | may be empty | 15289 7.3 | **ruled, not built** |
| `obligation` | what it must do | text | yes | 15289 7.3 | **ruled, not built** |
| `authority` | what it may do, and no one else | text | yes | 15289 7.3 | **ruled, not built** |
| `responsibility` | what it answers for | text | yes | 15289 7.3 | **ruled, not built** |
| `personas` | the personas that may fill it | list | yes | ours | **ruled, not built** |
| `isolates` | what it keeps apart, and what it gives back. A new agent role says this or is not added | text | yes | ours | **ruled, not built** |
| `resists` | the failure it is built against | text | yes | ours | **ruled, not built** |
| `independent_of` | the positions it may not share with, on the same work | list | may be empty | 15289 10.72 | **ruled, not built** |

**Ruled, not built** (RM 727). [Moves and roles](moves-and-roles.md) says what those who act on an order do. **The operator is commander and captain, one person** (operator, 2026-10-08), so neither is a position of its own. Every agent is *crew*, the *orchestrating session* included. The craftsman, the inspector, the coordinator and the surveillant each have a persona of their own. Existing roles stay until a side by side trial shows one is not needed (operator, 2026-10-27).

## Catalog edit

One change to a stored requirement or outcome.

- **In the standards:** Change to a requirement with its version and reason (29148 6.6.2). **Kind:** record.
- **Id:** its ledger event. **Kept in:** the ledger.
- **States:** none; it is a record of an event.
- **Approved by:** a reviewer, for wording; the operator alone, for meaning, which is a new requirement.
- **Ends when:** never changed.
- **Linked to:** changes one catalog record.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `subject` | the record edited | id | yes | 29148 6.6.2 | ruled, built |
| `field` | the field | text | yes | 29148 6.6.2 | ruled, built |
| `before` | what it said | any | or empty | 29148 6.6.2 | ruled, built |
| `after` | what it says | any | or empty | 29148 6.6.2 | ruled, built |
| `editor` | who made it | id | yes | 15289 9.2 | ruled, built |
| `approver` | who approved it: a reviewer may approve a change of wording (operator, 2027-01-01) | id | yes | 29148 6.6.2 | ruled, built |
| `reason` | why | text | yes | 29148 6.6.2 | **ruled, not built** |

A requirement already bound is never edited; a new one supersedes it. Four fields of an outcome stay editable after that: `owner`, `depends_on`, `governed_by` and `feature`.

## Ledger event

The envelope every event on the ledger has in common.

- **In the standards:** Record, generic content (15289 9.2). **Kind:** record.
- **Id:** its subject and time. **Kept in:** `.gzkit/ledger.jsonl`.
- **States:** none; it is a record of an event.
- **Approved by:** none; only `gz` writes one.
- **Ends when:** never changed, moved or deleted.
- **Linked to:** every state of every record is worked out from these.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `event` | what kind of thing happened | choice | yes | 15289 9.2 | ruled, built |
| `id` | the record it happened to | id | yes | 15289 9.2 | ruled, built |
| `ts` | when | text | yes | 15289 9.2 | ruled, built |
| `parent` | the catalog record above it; work and releases name nothing above them | id | when there is one | 15289 9.2 | ruled, built |
| `schema` | the version of the format | text | yes | 15289 9.2 | built |
| `actor` | the session or dispatch that wrote it | id | yes | 15289 9.2 | **ruled, not built** |

15289 9.2 asks who issued each record. Some events say and many do not, so every event is to carry `actor` (operator, 2027-01-01). An event is never edited; a mistake is answered by a [ledger correction](#ledger-correction).
