# The taxonomy, specified

{{STATUS}} This is the specification of every kind of record in gzkit's work taxonomy: what it is for, what it must hold, the states it passes through, who approves it and what ends it. In the standards' terms it is an information management plan (15289 10.22).

**What in force means** (operator, 2027-01-02: *"yes"*). gzkit is built from these pages, and they win over older design pages. The operator's word, the drydock contract and `AGENTS.override.md` come before them. A new ruling changes them the same day.

It covers {{NREC}} records and {{NF}} fields: {{BUILT}} are built, {{UNBUILT}} were ruled and never built, and {{PROP}} are proposed here. [The requirements model § 13]({{H}}) remains the home of the names and id forms; these pages say what each record holds.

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
| a unique id | [the requirements model § 13]({{H}}) |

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
| [work package]({{H}}) | a container of orders | the smallest planned unit of work |
| [task]({{H}}) | one commit | an action inside a process |
| operator | the person who decides | whoever runs the system; ours is nearest the *acquirer* |

An order that waited for the operator was called `accepted`, where the standards mean that the customer has accepted it. It is called `ready` now, and the operator's *proceed* is the acceptance (operator, 2027-01-01; not built).

## Every record

| Record | Id | Kept in | Built | Ruled, not built | Proposed |
|---|---|---|---|---|---|
{{ROWS}}
