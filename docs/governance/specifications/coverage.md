<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# Coverage

**Status: DRAFT, 2027-01-01. Nothing marked *proposed* is ruled.** The other pages ask what the standards say about each gzkit record. This one asks the reverse: for everything the standards name, does gzkit have it?

- **Met:** a gzkit record or page does that job today.
- **Specified:** these pages now say what it must hold, and it is not yet in use. Some of it waits for the operator's ruling, and some for the build.
- **Not needed:** with the reason.
- **Missing:** nothing says what it must be. The aim is none.

Each is a judgment, and none is a claim of conformance.

## What was missing, and where it is now

The first count found these with no home. Each is now specified. **None is in use yet.** Parts of the architecture description, the external boundary and the ruling exist already. The risk record, the emergency rule, the external boundary and the architecture description are ruled; the rest is proposed.

| What was missing | Where the standards ask | Now specified as |
|---|---|---|
| When a command, record kind or file format is retired | 15288 6.4.14 | [retirement record](release.md#retirement-record) |
| Where a risk was found, its type, and what answers it | 16085 6.4.3.3, 15289 10.52 | [risk, ruled 2027-01-01](control.md#risk) |
| Which rulings were never built | 15289 9.3 | [the ruling's `outstanding`](control.md#ruling) |
| The whole architecture, and whose questions it answers | 42010 6.1 | [architecture description](what-must-be-true.md#architecture-description) |
| The ways new work could be built, chosen before it starts | 15288 6.4.6 | [the order's `approach`](work.md#order-work-order-and-repair-order) |
| The outside tools gzkit needs, and which versions | 15289 10.28 | [external boundary](what-must-be-true.md#external-boundary) |
| What each number is for | 15939 6.3.2.3 | [measure](control.md#measure) |
| What is under control, and what happens in an emergency | 15289 10.9, 10.10 | [two standing rules](standing-rules.md) |
| Security, improvement and moving users, each in one place | 15289 10.24, 10.19, 10.65 | [three standing rules](standing-rules.md) |
| How independent a reviewer was | 15289 10.69, 10.72 | [the review's `independence`](control.md#review) |

## Every document the standards name

15289 clause 10 lists what a project may have to write down: 31 are met, 27 are specified here and not yet in use, 15 are not needed and 0 are missing, of 73.

| Clause | Document | | In gzkit |
|---|---|---|---|
| 10.2 | Acceptance plan | **specified** | the order's trials |
| 10.3 | Acceptance report | met | Gate 5 decision |
| 10.4 | Acquisition plan | not needed | no software is bought; paid model use is the operator's own subscription |
| 10.5 | Capacity plan | not needed | gzkit runs on the user's own machine, not as a service |
| 10.6 | Change request | **specified** | revision, a refused one kept too |
| 10.7 | Complaint procedure | not needed | one operator; a complaint is a problem report |
| 10.8 | Concept of operations | met | product requirements document, *Context & Background* and *User Stories & Use Cases* |
| 10.9 | Configuration management plan | **specified** | [standing rules](standing-rules.md#what-is-under-control) |
| 10.10 | Configuration management procedure | **specified** | [standing rules](standing-rules.md#when-something-cannot-wait); `gz` commands for the rest |
| 10.11 | Configuration status report | met | `gz state`, `gz status` and `gz wp order show`, worked out from the ledger |
| 10.12 | Contract | met | order, as an agreement; the drydock contract for a period out of service |
| 10.13 | Customer satisfaction survey | not needed | the operator is the customer and rules directly |
| 10.14 | Database design description | met | requirements model, *The store* |
| 10.15 | Design description | **specified** | order `approach` and `approved_fix`; the architecture description for the whole |
| 10.16 | Development plan | met | work package and its orders |
| 10.17 | Evaluation report | met | review, final inspection |
| 10.18 | Implementation procedure | met | the drydock page, § How an order runs; `.gzkit/rules/` |
| 10.19 | Improvement plan | **specified** | [standing rules](standing-rules.md#improving-how-gzkit-works) |
| 10.20 | Incident management procedure | met | `ghi-author`, `ghi-triage` and `ghi-close` skills |
| 10.21 | Incident report | met | problem report; gzkit keeps one record for both |
| 10.22 | Information management plan | **specified** | these specifications |
| 10.23 | Information management procedure | met | `gz` commands and their manpages |
| 10.24 | Information security plan | **specified** | [standing rules](standing-rules.md#security) |
| 10.25 | Installation report | not needed | a user installs from a package index and reports nothing back |
| 10.26 | Integration and test report | met | receipts; trial results once built |
| 10.27 | Integration plan | not needed | one code base on one branch, always integrated |
| 10.28 | Interface description | **specified** | external boundary; command manpages for the user's side |
| 10.29 | Life-cycle policy | met | requirements model § 12 and the charter |
| 10.30 | Life-cycle procedure | **specified** | [moves and roles](moves-and-roles.md) |
| 10.31 | Maintenance plan | met | repair package, return to service package, chore |
| 10.32 | Maintenance procedure | met | repair package's four sections; chore |
| 10.33 | Measurement procedure | **specified** | measure |
| 10.34 | Monitoring and control report | met | `gz status` and the session orientation |
| 10.35 | Operational concept | **specified** | the product requirements document's `scenarios` and `failure_scenarios` |
| 10.36 | Problem management procedure | met | `ghi-triage` and `ghi-close` skills |
| 10.37 | Problem report | met | problem report |
| 10.38 | Process description | **specified** | [moves and roles](moves-and-roles.md) |
| 10.39 | Process improvement report | **specified** | insight's `led_to`, read at each release |
| 10.40 | Product need assessment | met | product requirements document |
| 10.41 | Progress report | met | session handoff, `gz status` |
| 10.42 | Project management plan | **specified** | feature, work and repair packages, with the risks found in them; no budgets or schedules, on purpose |
| 10.43 | Proposal | not needed | no bids; an option put to the operator is in a ruling |
| 10.44 | Quality management plan | **specified** | the testing table is in force; control list entries and [moves and roles](moves-and-roles.md) are not yet |
| 10.45 | Quality management policy | met | the charter |
| 10.46 | Quality management procedure | met | the drydock page, § How an order runs; audit protocol |
| 10.47 | Release plan | **specified** | release package |
| 10.48 | Request for proposal | not needed | nothing is bought |
| 10.49 | Resource request | not needed | no shared resources to ask for |
| 10.50 | Review minutes | met | review |
| 10.51 | Risk action request | **specified** | a ruling's `options`, with the one recommended; the risk's `answered_by` holds what was chosen |
| 10.52 | Risk management plan | **specified** | [standing rules](standing-rules.md#risks) |
| 10.53 | Service catalog | not needed | gzkit is not a service |
| 10.54 | Service continuity and availability plan | not needed | not a service; back-out is on the release package |
| 10.55 | Service level agreement | not needed | not a service |
| 10.56 | Service report | not needed | not a service |
| 10.57 | Supplier management procedure | not needed | no suppliers under contract; outside tools are external boundaries |
| 10.58 | System architecture description | **specified** | architecture description |
| 10.59 | System element description | met | docstrings in the code |
| 10.60 | System requirements specification | met | catalog requirements and outcome specifications |
| 10.61 | Test procedure | met | scenario file; trial, once built |
| 10.62 | Test report | met | receipt; trial result, once built |
| 10.63 | Training documentation | met | `docs/user/quickstart.md` and the storybook |
| 10.64 | Training plan | not needed | one operator; agents are instructed by rules and skills |
| 10.65 | Transition plan | **specified** | release package's `back_out` and `migration` |
| 10.66 | Transition procedure | **specified** | [standing rules](standing-rules.md#moving-users-to-a-new-version) |
| 10.67 | User documentation | met | `docs/user/` |
| 10.68 | User notification | **specified** | release record's `changes`; retirement record |
| 10.69 | Validation plan | **specified** | the order's trials; the review's `independence` |
| 10.70 | Validation procedure | **specified** | trial |
| 10.71 | Validation report | **specified** | trial result; Gate 5 decision |
| 10.72 | Verification plan | **specified** | each requirement's `method` and `where`; the review's `independence` |
| 10.73 | Verification procedure | met | the testing table; proof |
| 10.74 | Verification report | met | proof, receipt |

## Every record the standards name

15289 9.3, Table 3: 13 are met, 5 are specified here and not yet in use, 4 are not needed and 0 are missing, of 22.

| Record | | In gzkit |
|---|---|---|
| Acceptance record | met | Gate 5 decision |
| Assessment record | met | final inspection |
| Availability record | not needed | not a service |
| Complaint record | met | problem report |
| Configuration record | met | catalog files, ledger, baseline |
| Decision record | met | architecture decision, ruling, Gate 5 decision |
| Delivery record | **specified** | release record |
| Disposal record | **specified** | retirement record |
| Incident record | met | problem report |
| Information item record | **specified** | these specifications, and Git |
| Integration record | met | the commit itself, on one branch |
| Knowledge management record | met | insight |
| Performance control record | not needed | not a service |
| Personnel skills record | not needed | no staff; dispatches name the model used |
| Problem record | met | problem report, discrepancy |
| Project authorization record | met | the operator's words opening a package |
| Quality activity record | met | review, chore run |
| Release record | **specified** | release record |
| Requirement record | met | catalog requirement, repair requirement |
| Risk record or profile | **specified** | risk, ruled; no likelihood or limits, on purpose |
| Skill development record | not needed | no staff |
| Test result record | met | trial result, receipt |

## Every process the standards name

15288 and 12207 share the same 30 processes under the same clause numbers: 17 are met, 12 are specified here and not yet in use, 1 are not needed and 0 are missing, of 30.

| Clause | Process | | In gzkit |
|---|---|---|---|
| 6.1.1 | Acquisition | met | the operator as *acquirer*: admits outcomes, opens orders, decides Gate 5. The buying half does not apply |
| 6.1.2 | Supply | met | agents as *supplier*: an order is the agreement. The selling half does not apply |
| 6.2.1 | Life cycle model management | met | requirements model |
| 6.2.2 | Infrastructure management | **specified** | external boundary; [standing rules](standing-rules.md#what-is-under-control) |
| 6.2.3 | Portfolio management | **specified** | feature package |
| 6.2.4 | Human resource management | not needed | no staff; positions and personas |
| 6.2.5 | Quality management | met | charter, chore |
| 6.2.6 | Knowledge management | met | insight, ruling, handoff |
| 6.3.1 | Project planning | met | work package, repair package, order |
| 6.3.2 | Project assessment and control | met | stop, discrepancy, review |
| 6.3.3 | Decision management | met | architecture decision, ruling, Gate 5 decision |
| 6.3.4 | Risk management | **specified** | risk, departure; [standing rules](standing-rules.md#risks) |
| 6.3.5 | Configuration management | **specified** | baseline, revision, catalog edit, release record, ledger event; [standing rules](standing-rules.md#what-is-under-control) |
| 6.3.6 | Information management | **specified** | these specifications |
| 6.3.7 | Measurement | **specified** | measure |
| 6.3.8 | Quality assurance | met | review, final inspection, chore run |
| 6.4.1 | Business or mission analysis | met | product requirements document |
| 6.4.2 | Stakeholder needs and requirements definition | met | product requirements document |
| 6.4.3 | System requirements definition | met | outcome, outcome specification, catalog requirement |
| 6.4.4 | System architecture definition | **specified** | architecture description, architecture decision |
| 6.4.5 | Design definition | **specified** | order `approach`; architecture description |
| 6.4.6 | System analysis | **specified** | order `approach` and `approved_fix`, each with its options |
| 6.4.7 | Implementation | met | task, maintenance record entry |
| 6.4.8 | Integration | met | every commit on one branch |
| 6.4.9 | Verification | met | proof, review, scenario file |
| 6.4.10 | Transition | **specified** | release package and record; [standing rules](standing-rules.md#moving-users-to-a-new-version) |
| 6.4.11 | Validation | **specified** | trial, trial result, Gate 5 decision |
| 6.4.12 | Operation | met | maintenance session, problem report and chore. The service half does not apply |
| 6.4.13 | Maintenance | met | problem report, repair requirement, repair package, repair order, return to service package, chore |
| 6.4.14 | Disposal | **specified** | retirement record |
