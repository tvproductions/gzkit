<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# The taxonomy, specified

**Status: in force since 2027-01-02, and every part is ruled.** Ruled does not mean built: each line says which. This is the specification of every kind of record in gzkit's work taxonomy: what it is for, what it must hold, the states it passes through, who approves it and what ends it. In the standards' terms it is an information management plan (15289 10.22).

**What in force means** (operator, 2027-01-02: *"yes"*). gzkit is built from these pages, and they win over older design pages. The operator's word, the drydock contract and `AGENTS.override.md` come before them. A new ruling changes them the same day.

It covers 52 records and 541 fields: 313 are built, 228 were ruled and never built, and 0 are proposed here. [The requirements model § 13](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) remains the home of the names and id forms; these pages say what each record holds.

| Page | Holds |
|---|---|
| [What it stands on](what-it-stands-on.md) | the charter, the doctrine above these pages, and what the whole rests on |
| [What must be true](what-must-be-true.md) | needs, outcomes, requirements, fixes, decisions |
| [Work](work.md) | packages, orders, tasks, chores |
| [Control](control.md) | problems, changes, stops, reviews, trials, Gate 5, rulings |
| [Release](release.md) | where the releases lead, what ships, what shipped and what is retired |
| [Moves and roles](moves-and-roles.md) | who may do what, in what order, and what refuses them |
| [Standing rules](standing-rules.md) | what is under control, emergencies, risks, measures, security, moving users |
| [Waiting list](waiting-list.md) | what the operator decided and these pages still lack |
| [Coverage](coverage.md) | everything the standards name, set against gzkit |
| [`records.schema.json`](records.schema.json) | the same fields, for a machine to check |

## How the records fit together

```text
need (PRD) -> outcome -> requirement ----.
                |                         >-- order -> task -> commit -> entry
GitHub issue --------------> fix --------'      |
                                                |-- trial -> trial result
decision governs outcomes and requirements      |-- proof, review, final inspection
package lists orders                            '-- Gate 5 -> accepted risks, departures
release carries outcomes and repairs; it ships what Gate 5 let proceed
```

**What sits above lists what sits below** (operator, 2027-01-01): a release lists packages, a package lists orders, an order lists tasks. The thing below names nothing above it, so it can stand alone or move. The catalog is the exception, by ruling: its entries never move, so each names the one above it. A record *about* something, such as a review or a proof, names what it is about.

Every link is a field holding an id. Most are held on one side only; an order and its fixes name each other, by ruling. Nothing is joined by the spelling of a name, and nothing is copied that an id can point to.

## What every record holds

15289 9.2 makes these a *shall* for any record. gzkit meets each one once, so no record repeats them.

| Content | How gzkit holds it |
|---|---|
| when it happened, and when it was recorded | the ledger event's time; for a file, its commit |
| status | the ledger, read at the time; never written on the record. The one exception is a decision's file, which mirrors it |
| scope and subject | the record's own first fields |
| who issued it | the operator, `g0`, or the dispatch that acted. Not on every event today; see [ledger event](control.md#ledger-event) |
| references | fields that hold ids |
| a unique id | [the requirements model § 13](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) |

Each record also names its **kind**, because 15289 clause 7 asks more of some kinds than others:

| Kind | Also holds | How gzkit meets it |
|---|---|---|
| plan (7.3) | approver; purpose; tasks; responsibilities; risks; how it is reviewed; how it changes and how it ends. Also budgets, schedules, staffing and training, left out below | each record's *Approved by* and *Ends when*; the order's fields; [moves and roles](moves-and-roles.md) |
| specification (7.8) | approver; assurance requirements; conditions and constraints; change history | `method` on the requirement; `where` and `assumptions` on the outcome specification; Git |
| procedure (7.5) | approver; ordered steps; inputs and outputs; what to do when it fails | the trial's `given`, `do`, `expect`; the chore's workflow |
| report (7.6) | who took part; how the results were reached; what was assumed; conclusions | the review's `coverage`, `replay`, `grounds`, `not_covered` and `verdict` |
| request (7.7) | who asks; what for; why | the revision's `change` and `reason`; the dispatch's `job` |
| description (7.2) | context, and the notation used | the position's own fields |

A glossary is asked of most kinds and met once, by the [glossary](control.md#glossary-term). It is not built, and the requirements model § 13 holds the words until it is.

**How long it is kept.** 15289 6.3 requires a rule. gzkit's history is kept for good: see [how long things are kept](standing-rules.md#how-long-things-are-kept).

## How to read a field

- **Required** says when it is owed. *May be empty* means the field is there and an empty list is an answer. *Or none* means the word is written, so that silence is never mistaken for it.
- **Standard** names the clause the field answers; *ours* means no standard asks for it. Matching a field to a clause is this page's judgment.
- **Standing** is one of: *ruled, built*; **ruled, not built**; *built*, with no ruling that says so; or *proposed*, which the operator has not ruled. A field is *built* when the code stores it, even under an older name. *Built* includes work in this tree that is not yet committed, and each such record says so.
- A field may be met by a reference (15289 3.1.11), so none of this asks for anything to be typed twice, or for a new document.

## What aligned means here

These pages are **aligned with** the standards below. They claim no conformance. Each standard was read from first line to last.

| Standard | Used for |
|---|---|
| ISO/IEC/IEEE 15289:2019 | what each kind of record holds; the list everything is checked against |
| ISO/IEC/IEEE 29148:2018 | requirements, sets of them, change, proof methods |
| ISO/IEC/IEEE 15288:2023, 12207:2026 | life cycle processes, all 30 |
| ISO/IEC/IEEE 14764:2022 | repair: kinds of maintenance, impact, the two approvals, retirement |
| ISO/IEC/IEEE 29119-3:2021 | trials, results, logs, environments, stops, incident reports |
| ISO/IEC/IEEE 42010:2022, 42030:2019, 42020:2019 | decisions, reviews, scope statements |
| ISO/IEC/IEEE 16326:2019 | packages and completion criteria |
| ISO/IEC/IEEE 16085:2021 | risk |
| ISO/IEC/IEEE 15026-2:2022 | what evidence must say |
| ISO/IEC/IEEE 32675:2022, 24748-1:2024, 24774:2021, 24765:2017, 15939:2017 | releases, decision gates, describing a move, words, measures |

**Two more may be used like the rest:** IEEE 1012-2024, on verification, and IEEE 730-2026, on quality assurance. gzkit is not an AI system, so their notice on AI systems does not bar it (operator, 2027-01-01). IEEE 1012 is the base for [how hard to check](standing-rules.md#how-hard-to-check). [IEEE 730 was evaluated](../ieee/730-evaluation-2027-01-01.md) the same day, and the five things it offers are ruled.

**What was left out on purpose.** The standards also ask plans for budgets, staffing, training and schedules, and contracts for price and disputes. gzkit serves one operator with agents, and a token budget is not a plan's budget, so none is asked for. [Coverage](coverage.md) gives the reason for each document not needed.

**Not specified here**, because they are not records of work: the session handoff and the decision to resume from one, a research session's record, an airlock crossing, and the ledger's marks that a file save began and ended.

**New kinds of id.** `TRL-` for a trial, `RSK-` for a risk and `RET-` for a retirement are ruled (operator, 2027-01-01). A [campaign plan](release.md#campaign-plan) is known by the date of its edition (operator, 2027-01-02). The requirements model's table of kinds does not have any of these yet.

## Words that mean something else in the standards

| Word | In gzkit | In the standards |
|---|---|---|
| outcome | something delivered | an observable result of a process |
| [work package](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | a container of orders | the smallest planned unit of work |
| [task](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | one commit | an action inside a process |
| operator | the person who decides | whoever runs the system; ours is nearest the *acquirer* |

An order that waited for the operator was called `accepted`, where the standards mean that the customer has accepted it. It is called `ready` now, and the operator's *proceed* is the acceptance (operator, 2027-01-01; not built).

## Every record

| Record | Id | Kept in | Built | Ruled, not built | Proposed |
|---|---|---|---|---|---|
| [Product requirements document](what-must-be-true.md#product-requirements-document) | [`PRD-<name>`](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | `docs/design/prd/` | 7 | 3 | 0 |
| [Family](what-must-be-true.md#family) | [three letters, `SES`](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | `data/catalog/families.json` | 4 | 1 | 0 |
| [Capability](what-must-be-true.md#capability) | [`SES1`](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | `data/catalog/capabilities.json` | 5 | 0 | 0 |
| [Outcome](what-must-be-true.md#outcome) | [`OUT-nnnn-<slug>`, code `SES1.4`](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | `data/catalog/outcomes.json` | 15 | 1 | 0 |
| [Outcome specification](what-must-be-true.md#outcome-specification) | [the outcome's id](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | a Markdown file under `docs/design/outcomes/`, named by the outcome; its approval on the ledger | 5 | 7 | 0 |
| [Catalog requirement](what-must-be-true.md#catalog-requirement) | [`REQ-nnnn-<slug>`](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | `data/catalog/reqs.json` | 11 | 2 | 0 |
| [Acceptance criterion](what-must-be-true.md#acceptance-criterion) | [none; it is read inside its requirement](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | inside its requirement or fix | 3 | 0 | 0 |
| [Scenario file](what-must-be-true.md#scenario-file) | [its outcome's code as a tag, `@SES1.4`](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | `features/` | 3 | 1 | 0 |
| [External boundary](what-must-be-true.md#external-boundary) | [its slug, written `external:<slug>`](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | `data/catalog/externals.json` | 3 | 2 | 0 |
| [Repair requirement](what-must-be-true.md#repair-requirement) | [`FIX-nnnn-<slug>`](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | `data/catalog/fixes.json` | 7 | 7 | 0 |
| [Architecture decision](what-must-be-true.md#architecture-decision) | [`ADR-nnnn-<slug>`, edition `-nnn`](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | `docs/design/decisions/`; its approval and retirement on the ledger | 21 | 1 | 0 |
| [Architecture description](what-must-be-true.md#architecture-description) | [one for the product](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | `docs/governance/hexagonal-architecture.md`, once completed; no second one is written | 3 | 4 | 0 |
| [Feature package](work.md#feature-package-record) | [`FP-nnnn-<slug>`](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | `data/catalog/feature_packages.json` | 0 | 8 | 0 |
| [Work package](work.md#work-package-record) | [`WP-nnnn-<slug>`](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | `data/catalog/work_packages.json` | 10 | 9 | 0 |
| [Repair package](work.md#repair-package-record) | [`RP-nnnn-<slug>`](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | `data/catalog/work_packages.json` | 12 | 5 | 0 |
| [Return to service package](work.md#return-to-service-package-record) | [`RTS-nnnn-<slug>`](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | `data/catalog/return_to_service.json` | 4 | 2 | 0 |
| [Order: work order and repair order](work.md#order-work-order-and-repair-order) | [`WO-nnnn-<slug>`, `RO-nnnn-<slug>`](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | `data/catalog/orders.json`; its moves on the ledger | 13 | 12 | 0 |
| [Task](work.md#task-record) | [`TASK-nnnnnn-<slug>`](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | the ledger | 4 | 4 | 0 |
| [Chore](work.md#chore) | [its slug](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | `.gzkit/chores/<slug>/`, and the chore registry | 12 | 0 | 0 |
| [Chore run](work.md#chore-run) | [its chore and its time](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | the ledger, one event for each run (operator, 2026-10-07); `proofs/CHORE-LOG.md` stays as the readable copy. Built in the log alone | 5 | 2 | 0 |
| [GitHub issue](control.md#github-issue) | [the GitHub issue number](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | GitHub | 4 | 16 | 0 |
| [Revision](control.md#revision) | [its ledger event](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | the ledger | 11 | 4 | 0 |
| [Stop](control.md#stop) | [its ledger event](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | the ledger | 12 | 0 | 0 |
| [Tag-out line](control.md#tag-out-line) | [`TAG-nnnn-<slug>`](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | the ledger | 15 | 0 | 0 |
| [Maintenance record entry](control.md#maintenance-record-entry) | [`ENT-nnnn-<slug>`](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | the ledger | 9 | 1 | 0 |
| [Dispatch](control.md#dispatch) | [`D-<16 hex>`](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | the ledger | 9 | 6 | 0 |
| [Review](control.md#review) | [its receipt's digest](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | the ledger | 21 | 2 | 0 |
| [Final inspection](control.md#final-inspection) | [`<order-id>/final`](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | the ledger | 2 | 4 | 0 |
| [Trial](control.md#trial) | [`TRL-nnnn-<slug>`](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | written out inside its order; each result on the ledger | 0 | 7 | 0 |
| [Trial result](control.md#trial-result) | [its ledger event](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | the ledger | 0 | 7 | 0 |
| [Proof](control.md#proof) | [its id on the ledger](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | the ledger | 5 | 4 | 0 |
| [Departure](control.md#departure) | [its id in the package](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | the package, with the operator's words on the ledger | 7 | 2 | 0 |
| [Alteration](control.md#alteration) | [its id in the package](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | the package | 3 | 0 | 0 |
| [Risk](control.md#risk) | [`RSK-nnnn-<slug>`](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | the ledger | 0 | 8 | 0 |
| [Gate 5 decision](control.md#gate-5-decision) | [its ledger event](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | the ledger | 11 | 4 | 0 |
| [Receipt](control.md#receipt) | [its run id](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | `artifacts/receipts/` | 7 | 3 | 0 |
| [Ruling](control.md#ruling) | [its time and words; a typed event is ruled](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | `.gzkit/handoffs/rulings.jsonl`; the ledger, once built | 4 | 9 | 0 |
| [Glossary term](control.md#glossary-term) | [the term](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | `data/glossary.json`, shown as `GLOSSARY.md` | 0 | 6 | 0 |
| [Insight](control.md#insight) | [its time](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | `.gzkit/insights/agent-insights.jsonl`; a hash on the ledger | 8 | 1 | 0 |
| [Measure](control.md#measure) | [its name](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | `data/measures.json` | 0 | 7 | 0 |
| [Maintenance session](control.md#maintenance-session) | [a random id](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | the ledger, and `.gzkit/mx.json` while open | 9 | 0 | 0 |
| [Contract amendment](control.md#contract-amendment) | [its ledger event](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | the ledger | 7 | 1 | 0 |
| [Ledger correction](control.md#ledger-correction) | [its ledger event](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | the ledger | 7 | 0 | 0 |
| [Control list entry](control.md#control-list-entry) | [the control's name](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | one list, derived from declarations beside each control | 0 | 11 | 0 |
| [Position](control.md#position) | [its name](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | the positions record, beside the glossary | 0 | 9 | 0 |
| [Catalog edit](control.md#catalog-edit) | [its ledger event](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | the ledger | 6 | 1 | 0 |
| [Ledger event](control.md#ledger-event) | [its subject and time](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | `.gzkit/ledger.jsonl` | 5 | 1 | 0 |
| [Campaign plan](release.md#campaign-plan) | [the date of its edition](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | `docs/governance/`; `data/active_campaign.json` names the one in force | 0 | 8 | 0 |
| [Release package](release.md#release-package) | [`GZ-<version>-<slug>`](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | `data/catalog/releases.json` (to be built) | 0 | 14 | 0 |
| [Release record](release.md#release-record) | [its ledger event, `release_recorded`](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | the ledger | 0 | 11 | 0 |
| [Retirement record](release.md#retirement-record) | [`RET-nnnn-<slug>`](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | the ledger | 0 | 10 | 0 |
| [Baseline](release.md#baseline) | [the id of the act that fixed it](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | the ledger | 4 | 0 | 0 |
