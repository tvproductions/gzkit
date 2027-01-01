<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# What must be true

**Status: every part is ruled, 2027-01-01, and it is not yet in force.** Ruled does not mean built: each line says which. The need, the outcomes that answer it, the requirements that pin each one down, and the decisions behind them. [Common content, sources and how to read a field](README.md) apply to every record here. The names are defined in [the requirements model § 13](../ieee/requirements-model.md#13-the-taxonomy-the-one-home).

[Product requirements document](#product-requirements-document) · [Family](#family) · [Capability](#capability) · [Outcome](#outcome) · [Outcome specification](#outcome-specification) · [Catalog requirement](#catalog-requirement) · [Acceptance criterion](#acceptance-criterion) · [Scenario file](#scenario-file) · [External boundary](#external-boundary) · [Repair requirement](#repair-requirement) · [Architecture decision](#architecture-decision) · [Architecture description](#architecture-description)

## Product requirements document

The need, in the operator's words: what the product is for and how the operator will judge it.

- **In the standards:** Stakeholder requirements specification (29148 8.3, 9.4); operational concept (29148 Annex A). **Kind:** specification.
- **Id:** `PRD-<name>`. **Kept in:** `docs/design/prd/`.
- **States:** `draft → approved`, by edition (ruled, not built).
- **Approved by:** operator.
- **Ends when:** never; a new edition replaces it.
- **Linked to:** each need is met by requirements that name it.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `purpose` | why the product exists and for whom | text | yes | 29148 9.4 | built |
| `scope` | what it will do, and what it will not | text | yes | 29148 9.4 | built |
| `needs` | each need: its `FR-nnn`, its statement and its status | list | yes | 29148 5.2.8 | built |
| `need_reasons` | for each need, why it is needed and how much it matters | list | yes | 29148 5.2.8 | **ruled, not built** |
| `quality_needs` | needs about speed, safety, cost of use and where it must run | list | yes | 29148 9.4 | built |
| `assumptions` | what is taken to be true, each to be checked | list | yes | 29148 5.2.7 | built |
| `scenarios` | how a person uses it, in normal use | list | yes | 29148 9.4 | built |
| `failure_scenarios` | what a person meets when it fails or is degraded | list | yes | 29148 9.4 | **ruled, not built** |
| `left_out` | needs considered and not taken, with the reason | list | no | 29148 9.4 | **ruled, not built** |
| `satisfaction` | how the operator will judge each need met | list | yes | 15289 10.60 | built |

Ruled: the operator writes it, and every need has a disposition (RM 353, 903). Built as one document, `PRD-GZKIT-1.0.0.md`. Its use cases cover normal use; failure and degraded use (29148 Annex A) are missing. The operator approved it on 2026-10-25 (*"it should have never stayed in draft for that long"*); approval by edition is ruled and not built. A PRD names the next major version.

## Family

One area of responsibility, so that capabilities have one place each.

- **In the standards:** None; a grouping of our own. **Kind:** record.
- **Id:** three letters, `SES`. **Kept in:** `data/catalog/families.json`.
- **States:** none.
- **Approved by:** operator.
- **Ends when:** the operator retires it once it holds no live capability.
- **Linked to:** holds capabilities.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `code` | the three letters, never reused | id | yes | ours | ruled, built |
| `band` | product, or common to all products | choice | yes | ours | ruled, built |
| `name` | its name | text | yes | ours | ruled, built |
| `scope` | one sentence: what belongs here | text | yes | ours | ruled, built |
| `retired` | whether it is closed to new capabilities | yes/no | yes | ours | **ruled, not built** |

## Capability

A named group of outcomes. It carries no work.

- **In the standards:** None; a grouping of our own. **Kind:** record.
- **Id:** `SES1`. **Kept in:** `data/catalog/capabilities.json`.
- **States:** none.
- **Approved by:** operator.
- **Ends when:** the operator retires it once every outcome is released or withdrawn.
- **Linked to:** in one family; holds outcomes.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `code` | the family's code and a number | id | yes | 29148 5.2.8 | ruled, built |
| `family` | the family it is in | id | yes | ours | ruled, built |
| `name` | its name | text | yes | ours | ruled, built |
| `scope` | what belongs here | text | yes | ours | ruled, built |
| `retired` | whether it is closed to new outcomes | yes/no | yes | ours | ruled, built |

## Outcome

One thing delivered that the operator can look at and judge.

- **In the standards:** A deliverable with its acceptance criteria (15289 10.2). **The word differs:** in 24774 an outcome is an observable result of a process, never a deliverable. **Kind:** record.
- **Id:** `OUT-nnnn-<slug>`, code `SES1.4`. **Kept in:** `data/catalog/outcomes.json`.
- **States:** `queued → designing → specified → verified → validated → released`. Beside them `blocked` and `deferred`; `withdrawn` ends it, and only before release. A reopening returns it to `designing`.
- **Approved by:** operator admits it.
- **Ends when:** `released` by a release record, or `withdrawn` by the operator.
- **Linked to:** in one capability; has requirements; delivered by orders; shipped by a release.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `id` | its record id | id | yes | 15289 9.2 | ruled, built |
| `code` | its place in the catalog | id | yes | ours | ruled, built |
| `capability` | the capability it is in | id | yes | ours | ruled, built |
| `statement` | what will be delivered | text | yes | 15289 10.2 | ruled, built |
| `source` | where it came from: the door it entered by, and the record behind it. The doors are a feature package, a research session, a deferred finding, the operator, or a decision | group | yes | 29148 5.2.8 | ruled, built |
| `owner` | who answers for it | text | yes | 29148 5.2.8 | ruled, built |
| `user_facing` | whether a user meets it | yes/no | yes | ours | ruled, built |
| `modules` | the code it owns | list | yes | ours | ruled, built |
| `depends_on` | outcomes it needs first | list | may be empty | ours | ruled, built |
| `governed_by` | the decisions it follows | list | may be empty | ours | ruled, built |
| `specification` | its specification document, below | id | from `specified` | 15289 7.8 | ruled, built |
| `feature` | its scenario file | id | when user-facing | ours | ruled, built |
| `retired` | whether its code is closed | yes/no | yes | ours | ruled, built |
| `reopening` | when it is reopened: the requirements unlocked, and why | group | at a reopening | 29148 6.6.2 | ruled, built |
| `revisit_condition` | when a deferred one is looked at again | text | when deferred | ours | **ruled, not built** |
| `words` | the operator's words, with `g0`, at a reopening or a withdrawal | text | at either | 15289 9.2 | ruled, built |

The operator approves its specification. `validated` is worked out from proofs and Gate 5s, never declared. Once a requirement of it is bound, its `statement`, `modules` and `user_facing` are locked until a reopening; `owner`, `depends_on`, `governed_by` and `feature` stay editable. Retiring what it shipped is a new outcome, never a withdrawal (RP-0005, 2026-10-31).

## Outcome specification

What the operator approves before an outcome is built.

- **In the standards:** Specification (15289 7.8); system requirements specification (29148 9.5). **Kind:** specification.
- **Id:** the outcome's id. **Kept in:** a Markdown file under `docs/design/outcomes/`, named by the outcome; its approval on the ledger.
- **States:** approved by document commit and requirement list; renewed when the promised result or the requirements change (RM § 13.6).
- **Approved by:** operator.
- **Ends when:** replaced by a later approval.
- **Linked to:** belongs to one outcome.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `outcome` | the outcome it specifies | id | yes | 15289 7.8 | ruled, built |
| `promise` | what will be delivered, for whom, and why | text | yes | 15289 7.8 | **ruled, not built** |
| `scope` | what it will and will not do | text | yes | 29148 9.5 | **ruled, not built** |
| `requirements` | the ids it is made of, never their text | list | yes | 29148 5.2.6 | ruled, built |
| `where` | the systems and versions it must work on | list | yes | 29148 6.5.2.2 | **ruled, not built** |
| `assumptions` | what is taken to be true | list | may be empty | 29148 5.2.7 | **ruled, not built** |
| `scenarios` | how the operator will see it work, and see it refuse or fail well | list | yes | 29148 9.5 | **ruled, not built** |
| `servicing` | how it is tested, how it is switched off, and what shows that it is off | text | or `NA` | ours | **ruled, not built** |
| `unknowns` | open questions; none may remain at approval | list | may be empty | 29148 5.2.6 | **ruled, not built** |
| `commit` | the commit that holds the approved text | id | at approval | 15289 7.8 | ruled, built |
| `attestor` | `g0` | id | at approval | 15289 7.8 | ruled, built |
| `words` | the operator's words approving it | text | at approval | 15289 7.8 | ruled, built |

Ruled to exist and to be approved, and the approval is built (`outcome_specification_approved`). What the document itself must say is ruled too, and not built (operator, 2027-01-01). `where` and `assumptions` are stated here once for every requirement under it. Conditions of acceptance are left out on purpose: its requirements and scenarios already give them. By approving it the operator also confirms that its requirements cover what is promised (2026-12-16).

## Catalog requirement

One thing that must be true, with its own proof.

- **In the standards:** Requirement (29148 3.1.19, 5.2.4, 5.2.5). **Kind:** record.
- **Id:** `REQ-nnnn-<slug>`. **Kept in:** `data/catalog/reqs.json`.
- **States:** proof only: `SATISFIED`, `UNSATISFIED`, `UNKNOWN`. Bound by a freeze; a bound one is never edited, only superseded.
- **Approved by:** operator, at the freeze (RM 353).
- **Ends when:** superseded, or withdrawn with its outcome.
- **Linked to:** serves needs; in one outcome; bound by one open order at a time; proved by proofs.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `id` | its id, never changed or reused | id | yes | 29148 5.2.8 | ruled, built |
| `statement` | the subject, what it must do and why it is needed; one obligation, no solution | text | yes | 29148 5.2.4, 5.2.8 | ruled, built |
| `criteria` | pass or fail tests of it, below | list | yes | 29148 5.2.5 | ruled, built |
| `kind` | behavior, support or structural fence; sets how it is proved: `BEHAVIOR`, `SUPPORT`, `STRUCTURAL-FENCE` | choice | yes | 29148 5.2.8 | ruled, built |
| `method` | how it is shown: test, demonstration, inspection or analysis | choice | yes | 29148 6.5.2.2 | **ruled, not built** |
| `where` | the systems and versions it must hold on | list | when narrower than its outcome's | 29148 6.5.2.2 | **ruled, not built** |
| `member_of` | the outcome it belongs to | id | yes | ours | ruled, built |
| `derives_from` | the needs it serves | list | yes | 29148 6.4.3.5 | ruled, built |
| `applies_to` | what it governs, for a quality requirement | list | may be empty | ours | ruled, built |
| `significant` | whether it forces an architecture decision | yes/no | yes | ours | ruled, built |
| `decided_by` | the decision that settles it | id | when significant and decided | 29148 6.4.3.5 | ruled, built |
| `supersedes` | the requirement it replaces | id | when it replaces one | 29148 6.6.2 | ruled, built |
| `edits` | how many wording edits it has had | number | yes | 29148 5.2.8 | ruled, built, under its old name, `revision` |

The reason belongs in the statement and priority is met by the package, both by ruling (RM 347, 349), so neither is a field. The nine characteristics (29148 5.2.5) are checked one requirement at a time; the set is checked by the reviewer, before the freeze. What a requirement assumes is held by its outcome specification, and so is where it must hold, unless the requirement is narrower (operator, 2027-01-01).

## Acceptance criterion

One case a requirement must meet.

- **In the standards:** Expected result under stated conditions (29119-3 8.3.3). **Kind:** part of a record.
- **Id:** none; it is read inside its requirement. **Kept in:** inside its requirement or fix.
- **States:** none.
- **Approved by:** with its requirement.
- **Ends when:** with its requirement.
- **Linked to:** proofs and trials show it, through the requirement.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `state_or_input` | the starting conditions and what is done | text | yes | 29119-3 8.3.3 | ruled, built |
| `required_outcome` | what must result | text | yes | 29119-3 8.3.3 | ruled, built |
| `evidence` | how that is seen | text | yes | 29148 6.5.2.2 | ruled, built |

The standards give every test case an id (29119-3 8.3.3.2). A number inside a requirement would be a sub-id, which the operator ruled out on 2026-12-07, so tracing stops at the requirement. The trial, which is the test case, has an id.

## Scenario file

The behavior of one user-facing outcome, written so a machine can run it.

- **In the standards:** Test cases in a test procedure (15289 10.61, 29119-3 8.3.3). **Kind:** procedure.
- **Id:** its outcome's code as a tag, `@SES1.4`. **Kept in:** `features/`.
- **States:** none; each run is a proof.
- **Approved by:** with its requirement.
- **Ends when:** its outcome is withdrawn or retired.
- **Linked to:** shows one outcome; each scenario proves one requirement.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `tag` | the code of the outcome it shows | id | yes | 29119-3 8.3.3 | **ruled, not built** |
| `title` | the behavior, in a few words | text | yes | 29119-3 8.3.3 | built |
| `scenarios` | each one: starting conditions, action and expected result | list | yes | 29119-3 8.3.3 | ruled, built |
| `requirements` | the requirement each scenario proves, as a tag on it | list | yes | 29148 6.4.3.5 | ruled, built |

58 of the 85 scenario files name requirements, mostly of the old form. None yet carries an outcome's code.

## External boundary

Something outside gzkit that an outcome depends on.

- **In the standards:** Interface to an external system (15289 10.28). **Kind:** record.
- **Id:** its slug, written `external:<slug>`. **Kept in:** `data/catalog/externals.json`.
- **States:** none.
- **Approved by:** operator; ruled, not built.
- **Ends when:** the operator retires it once no outcome names it.
- **Linked to:** outcomes name it in `depends_on`.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `slug` | its short name | id | yes | 15289 10.28 | ruled, built |
| `name` | what it is | text | yes | 15289 10.28 | ruled, built |
| `scope` | what crosses the boundary | text | yes | 15289 10.28 | ruled, built |
| `versions` | the versions gzkit works with | list | yes | 15289 10.28 | **ruled, not built** |
| `on_failure` | what gzkit does when it is missing or fails | text | yes | 15289 10.28 | **ruled, not built** |

Built, and empty: Git, GitHub and the agents' own tools are all used and none is listed.

**Git, GitHub and the agents' tools are listed, with the versions gzkit is known to work with** (operator, 2027-01-01: *"approve group 6"*; not built). [The sweep](standing-rules.md#when-work-is-checked) compares them with what is out now.

## Repair requirement

What must be true again, for one reported problem.

- **In the standards:** Firm requirements for the modification (14764 6.2.4); the same rules as any requirement (29148 5.2.4, 5.2.5). **Kind:** record.
- **Id:** `FIX-nnnn-<slug>`. **Kept in:** `data/catalog/fixes.json`.
- **States:** proof only, as a requirement; `superseded` or `withdrawn` by its order's Gate 5.
- **Approved by:** operator, by choosing the fix at the freeze.
- **Ends when:** holds once its order proceeds.
- **Linked to:** answers one issue; listed by one order; may restore a requirement.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `id` | its id | id | yes | 29148 5.2.8 | **ruled, not built** |
| `problem` | the one issue it answers | id | yes | 14764 6.2.9 | ruled, built |
| `statement` | what must hold again | text | yes | 29148 5.2.4 | ruled, built |
| `criteria` | its pass or fail cases | list | yes | 29148 5.2.5 | ruled, built |
| `kind` | as for a requirement: `BEHAVIOR`, `SUPPORT`, `STRUCTURAL-FENCE` | choice | yes | ours | ruled, built |
| `method` | how it is shown: `test`, `demonstration`, `inspection`, `analysis` | choice | yes | 29148 6.5.2.2 | **ruled, not built** |
| `where` | the systems and versions it must hold on | list | yes | 29148 6.5.2.2 | **ruled, not built** |
| `cause` | the root cause, or that it is not known | text | yes | 15289 10.37 | **ruled, not built** |
| `maintenance` | what kind of repair it is: `corrective`, `preventive`, `adaptive`, `perfective`, `emergency` | choice | yes | 14764 3.1.8 | **ruled, not built** |
| `affects` | what else the change touches | list | yes | 14764 6.2.7 | **ruled, not built** |
| `aligns_to` | the catalog requirement it restores | id | when there is one | 29148 6.4.3.5 | ruled, built |
| `supersedes` | the fix it replaces after a redirect | id | when it replaces one | ours | ruled, built |
| `repeats` | the earlier fix of the same thing | id | when it recurs | 14764 6.1.9 | **ruled, not built** |
| `edits` | how many wording edits it has had | number | yes | 29148 5.2.8 | ruled, built, under its old name, `revision` |

**Not built as a record of its own.** Today's repair requirement is a `REQ-` held on the package. New behavior is never a fix: it is bound by a work order. *Perfective* is for a refactor, which leaves behavior as it was (RM § 12). *Adaptive* is a repair only when something gzkit already promised has stopped holding; see [repair or new work](standing-rules.md#repair-or-new-work).

## Architecture decision

One decision about how the product is built, and why.

- **In the standards:** Architecture decision and rationale (42010 6.10.1, 6.10.2); decision record (15289 9.3). **Kind:** record.
- **Id:** `ADR-nnnn-<slug>`, edition `-nnn`. **Kept in:** `docs/design/decisions/`; its approval and retirement on the ledger.
- **States:** `proposed → Current → Retired`, by edition.
- **Approved by:** operator, one edition at a time.
- **Ends when:** retired when a later decision replaces it.
- **Linked to:** decides significant requirements; governs outcomes.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `id` | its id | id | yes | 42010 6.10.1 | ruled, built |
| `title` | the decision, named in a few words | text | yes | 42010 6.10.1 | ruled, built |
| `revision` | its edition number | number | yes | 42010 6.10.1 | ruled, built |
| `state` | `proposed`, `Current` or `Retired`; the ledger decides it and the file mirrors it | choice | yes | 42010 6.10.1 | ruled, built |
| `scope` | what the decision covers | text | yes | 42010 6.10.1 | ruled, built |
| `context` | the problem and the forces on it | text | yes | 42010 6.10.1 | ruled, built |
| `alternatives` | what else was considered, and why not | list | yes | 42010 6.10.1, 6.10.2 | ruled, built |
| `decision` | what was decided | text | yes | 42010 6.10.1 | ruled, built |
| `rationale` | why this one | text | yes | 42010 6.10.2 | ruled, built |
| `consequences` | what follows, good and bad | list | yes | 42010 6.10.1 | ruled, built |
| `assumptions` | what it takes to be true; a false one calls for a new decision | list | may be empty | 42010 6.10.1 | **ruled, not built** |
| `confirmation` | links to the evidence that it was followed | list | no | ours | ruled, built |
| `decision_date` | when it was decided | text | yes | 42010 6.10.1 | ruled, built |
| `revision_date` | when this edition was written | text | yes | 42010 6.10.1 | ruled, built |
| `approved_by` | `g0` | id | once approved | 42010 6.10.1 | ruled, built |
| `approved_revision` | the edition approved | number | once approved | 42010 6.10.1 | ruled, built |
| `approval_ref` | the ledger event that holds the operator's words | id | once approved | 15289 9.3 | ruled, built |
| `approved_commit` | the commit that holds the approved text | id | once approved | 42010 6.10.1 | ruled, built |
| `approved_hash` | the fingerprint of the approved text, so that a later change shows | id | once approved | ours | ruled, built |
| `retired_date` | when it was retired | text | when retired | 42010 6.10.1 | ruled, built |
| `retired_reason` | why | text | when retired | 42010 6.10.1 | ruled, built |
| `replaced_by` | the decision that replaces it | id | when one does | 42010 6.10.1 | ruled, built |

Ruled 2026-11-08 and built, and no decision is written in this form yet. One decision each; no checklist, no work and no release. What it governs is not a field here: requirements name it in `decided_by` and outcomes in `governed_by`, so the link is held once. A change that keeps the choice is a new edition; a different choice is a new decision.

## Architecture description

The whole of how gzkit is built, and whose worries it answers.

- **In the standards:** Architecture description (42010 6.1, 15289 10.58). **Kind:** description.
- **Id:** one for the product. **Kept in:** `docs/governance/hexagonal-architecture.md`, once completed; no second one is written.
- **States:** current, by edition.
- **Approved by:** operator; ruled, not built.
- **Ends when:** never; a new edition replaces it.
- **Linked to:** rests on decisions; describes the modules that outcomes own.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `subject` | what it describes, and where that runs | text | yes | 42010 6.1 | built |
| `purpose` | what the description is for, and who reads it | text | yes | 42010 6.1 | built |
| `stakeholders` | who has a stake: the operator, projects that adopt gzkit and their end users, the agents that work in it, and the checks and rules that act in it | list | yes | 42010 6.2 | **ruled, not built** |
| `concerns` | what each of them needs it to answer, written as a question | list | yes | 42010 6.4 | **ruled, not built** |
| `views` | each picture of the whole, what it shows, and the concerns it answers; every concern is in at least one | list | yes | 42010 6.6, 6.7 | **ruled, not built** |
| `known_mismatches` | where the code, or another view, does not match | list | or *none* | 42010 6.9.1 | built |
| `limits` | what it leaves out, and why | text | or *none* | 42010 6.2 | **ruled, not built** |

The page that exists gives the parts, the principles and the measured gaps. It names no stakeholders or concerns. Adopting projects get the same form for their own product. The decisions it rests on are not listed here: `gz` can work them out from the current ones (operator, 2027-01-01).

**The map of parts is approved as a [decision](#architecture-decision), and kept current.** Before an order is frozen, each file it touches is placed on the map, and a change to the map needs its own approved decision (operator, 2026-11-08). The operator's style rules are one list, and only the operator adds to it. Not built.
