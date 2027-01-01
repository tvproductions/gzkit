<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# Release

**Status: DRAFT, 2027-01-01. Nothing marked *proposed* is ruled.** What ships, what shipped, what is retired, and the fixed points in between. [Common content, sources and how to read a field](README.md) apply to every record here. The names are defined in [the requirements model § 13](../ieee/requirements-model.md#13-the-taxonomy-the-one-home).

[Release package](#release-package) · [Release record](#release-record) · [Retirement record](#retirement-record) · [Baseline](#baseline)

## Release package

What one version will carry, and how it will be judged fit to ship.

- **In the standards:** Release plan (15289 10.47). **Kind:** plan.
- **Id:** `GZ-<version>-<slug>`. **Kept in:** `data/catalog/releases.json` (to be built).
- **States:** open while its contents can change, then closed.
- **Approved by:** operator.
- **Ends when:** the operator's release attestation, through `gz closeout`.
- **Linked to:** lists outcomes, work packages, repair packages and single orders; closes with one release record.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `id` | its id, which carries the version | id | yes | 15289 10.47 | **ruled, not built** |
| `goal` | what this version is for | text | yes | 15289 7.3 | *proposed* |
| `outcomes` | the outcomes it carries | list | yes, or repairs | 15289 10.47 | **ruled, not built** |
| `work_packages` | the work packages it carries; one can be moved to a later release whole | list | may be empty | ours | **ruled, not built** |
| `repairs` | the repair packages it carries | list | yes, or outcomes | 15289 10.47 | **ruled, not built** |
| `orders` | finished work orders of packages not yet closed | list | may be empty | 15289 10.47 | **ruled, not built** |
| `pull_order` | the order the operator wants them in | list | may be empty | ours | **ruled, not built** |
| `verification` | how it is tried before it ships; the full suite must pass | text | yes | 15289 10.47 | *proposed*, as a field; that the full suite must pass first is ruled |
| `known_errors` | open problems it will ship with | list | or *none* | 15289 10.47 | *proposed* |
| `accepted` | departures and accepted risks it will ship with | list | or *none* | ours | *proposed* |
| `risks` | risks found in shipping it, by id | list | or *none* | 15289 10.47 | *proposed* |
| `back_out` | how a user returns to the version before | text | yes | 15289 10.47 | *proposed* |
| `migration` | what a user must do to keep old records readable, or that nothing is needed | text | yes | 15289 10.65, 10.66 | *proposed* |

**The version** is the operator's, with a floor (RP-0004, ruling 4): only a PRD version change allows a major, any outcome needs at least a minor, and repairs alone make a patch. An empty package is legal while it is open.

## Release record

What was shipped, exactly.

- **In the standards:** Release record (15289 9.3); user notification (15289 10.68). **Kind:** record.
- **Id:** its ledger event, `release_recorded`. **Kept in:** the ledger.
- **States:** none; it is a record of an event.
- **Approved by:** operator.
- **Ends when:** never changed.
- **Linked to:** closes one release package.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `release` | the release package it closes | id | yes | 15289 9.3 | **ruled, not built** |
| `version` | the version | id | yes | 15289 9.3 | **ruled, not built** |
| `commit` | the commit shipped | id | yes | 15289 9.3 | **ruled, not built** |
| `outcomes` | the outcomes shipped | list | yes, or repairs | 15289 9.3 | **ruled, not built** |
| `repairs` | the repairs shipped | list | yes, or outcomes | 15289 9.3 | **ruled, not built** |
| `delivered_by` | the closed packages, completed orders and issues that delivered them | list | yes | 15289 9.3 | **ruled, not built** |
| `changes` | what is different for a user | text | yes | 15289 10.68 | *proposed* |
| `known_errors` | problems shipped, with any way round | list | or *none* | 15289 9.3 | *proposed* |
| `files` | each file released, with its checksum | list | yes | 32675 6.3.5.3 | *proposed* |
| `evidence` | the full test run and the trials | list | yes | 15289 9.3 | **ruled, not built** |
| `words` | the operator's words | text | yes | 15288 6.3.5.3 | **ruled, not built** |

`delivered_by` was ruled (RM 254, 399; the contract's own diagram) and is missing from the later list at RM 813.

## Retirement record

Something taken out of service for good: what, why, and what to use in its place.

- **In the standards:** Disposal record (15289 9.3); user notification (15289 10.68); disposal (14764 7.2.4, 12207 6.4.14.3). **Kind:** record and notice.
- **Id:** `RET-nnnn-<slug>` (proposed). **Kept in:** the ledger.
- **States:** announced, then retired.
- **Approved by:** operator.
- **Ends when:** the release that removes it.
- **Linked to:** names what replaces it; shipped by a release.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `id` | its id | id | yes | 15289 9.2 | *proposed* |
| `subject` | what is retired: a command, a record kind or a file format. Never an outcome | id | yes | 15289 9.3 | *proposed* |
| `reason` | why | text | yes | 15289 10.68 | *proposed* |
| `replacement` | what to use, or *none* | text | yes | 14764 7.2.4 | *proposed* |
| `notice` | when users were told, and where | text | yes | 15289 10.68 | *proposed* |
| `last_version` | the last version that has it | id | yes | ours | *proposed* |
| `release` | the release that removes it | id | once retired | ours | *proposed* |
| `kept` | what of its records is kept, where, and how it is still read | text | yes | 12207 6.4.14.3 | *proposed* |
| `words` | the operator's words | text | yes | 15289 9.2 | *proposed* |

**Proposed whole.** Decisions, outcomes and chores record their own end. Nothing does for a command, a record kind or a file format, and retiring the OBPI at step 8 is the first that needs it. Retiring behavior already shipped is a new outcome, by ruling.

## Baseline

An approved version of something, fixed at a moment, that later change is measured against.

- **In the standards:** Baseline (29148 3.1.3, 15288 6.3.5.3). **Kind:** record.
- **Id:** the id of the act that fixed it. **Kept in:** the ledger.
- **States:** fixed; never edited.
- **Approved by:** whoever approves the act that makes it.
- **Ends when:** a later baseline replaces it.
- **Linked to:** made by a freeze, an approval or a release.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `fixes` | what is fixed: an order's requirements, an outcome's specification, or a release | list | yes | 29148 3.1.3 | ruled, built |
| `at` | the exact revision or commit of each | list | yes | 29148 3.1.3 | ruled, built |
| `by` | who approved it; recorded for a specification and a decision, and for a freeze only on a repair order | id | yes | 29148 3.1.3 | built |
| `act` | the freeze, the approval or the release that fixed it | id | yes | 15288 6.3.5.3 | built |

Not a record of its own. It is part of the act that makes it.
