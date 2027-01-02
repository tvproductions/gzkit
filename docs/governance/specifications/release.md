<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# Release

**Status: every part is ruled, 2027-01-01, and it is not yet in force.** Ruled does not mean built: each line says which. Where the releases lead, what ships, what shipped, what is retired, and the fixed points in between. [Common content, sources and how to read a field](README.md) apply to every record here. The names are defined in [the requirements model § 13](../ieee/requirements-model.md#13-the-taxonomy-the-one-home).

[Campaign plan](#campaign-plan) · [Release package](#release-package) · [Release record](#release-record) · [Retirement record](#retirement-record) · [Baseline](#baseline)

## Campaign plan

Where gzkit is heading, and in what order it gets there. The product requirements document says what gzkit must be, a release package says what ships next, and this connects the two.

- **In the standards:** No document of its own; the nearest is portfolio management (15288 6.2.3). **Kind:** plan.
- **Id:** the date of its edition. **Kept in:** `docs/governance/`; `data/active_campaign.json` names the one in force.
- **States:** `draft → in force → replaced`, by edition.
- **Approved by:** operator.
- **Ends when:** its goal is met, or a new edition replaces it.
- **Linked to:** points to capabilities, feature packages, outcomes and release packages; holds no work.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `edition` | the date of this edition | id | yes | ours | **ruled, not built** |
| `goal` | the one goal it works toward, such as a stable 1.0 | text | yes | 15289 7.3 | **ruled, not built** |
| `waypoints` | the points on the way, in order; for each, what must be true there and how that is read | list | yes | ours | **ruled, not built** |
| `goal_conditions` | what must be true for the goal to be met, and how each is read | list | yes | ours | **ruled, not built** |
| `abilities` | the abilities to build up, in order, each pointing to its capability, feature package or outcome | list | yes | ours | **ruled, not built** |
| `releases` | the releases that lead there, in order | list | once planned | ours | **ruled, not built** |
| `replaces` | the edition it replaces, and what became of each goal and condition in that one | text | when it replaces one | ours | **ruled, not built** |
| `words` | the operator's words approving it | text | once approved | 15289 9.2 | **ruled, not built** |

Ruled 2027-01-02, and not built (operator: *"A"*, to its own short record; 2026-10-09: *"a campaign focuses these abilities for specified goals"*).

**It stays short.** It holds no counts, no lists of work and no history of amendments: counts are read live, work lives in packages and orders, and Git keeps the older text. A change to it is a new edition.

**One waypoint is already chosen:** before 1.0, gzkit is proven on a project that is not gzkit (operator, 2026-10-07: *"A waypoint before 1.0"*).

**The first edition of this kind is written after the return to service.** Every goal, waypoint and 1.0 condition in the plan of 2026-09-20 is carried over, or dropped only on the operator's word. Until then that plan stays on record as the one in force.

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
| `goal` | what this version is for | text | yes | 15289 7.3 | **ruled, not built** |
| `outcomes` | the outcomes it carries, from a feature package or on their own | list | yes, or repairs | 15289 10.47 | **ruled, not built** |
| `feature_packages` | the feature packages it carries, whole or in part | list | may be empty | ours | **ruled, not built** |
| `work_packages` | the work packages it carries; one can be moved to a later release whole | list | may be empty | ours | **ruled, not built** |
| `repairs` | the repair packages it carries | list | yes, or outcomes | 15289 10.47 | **ruled, not built** |
| `orders` | finished work orders of packages not yet closed | list | may be empty | 15289 10.47 | **ruled, not built** |
| `pull_order` | the order the operator wants them in | list | may be empty | ours | **ruled, not built** |
| `verification` | how it is tried before it ships; the full suite must pass | text | yes | 15289 10.47 | **ruled, not built** |
| `known_errors` | open problems it will ship with | list | or *none* | 15289 10.47 | **ruled, not built** |
| `accepted` | departures and accepted risks it will ship with | list | or *none* | ours | **ruled, not built** |
| `risks` | risks found in shipping it, by id | list | or *none* | 15289 10.47 | **ruled, not built** |
| `back_out` | how a user returns to the version before | text | yes | 15289 10.47 | **ruled, not built** |
| `migration` | what a user must do to keep old records readable, or that nothing is needed | text | yes | 15289 10.65, 10.66 | **ruled, not built** |

**The version** is the operator's, with a floor (RP-0004, ruling 4): only a PRD version change allows a major, any outcome or revised promise needs at least a minor, and repairs alone make a patch. [Which version carries a changed promise](standing-rules.md#repair-or-new-work) was ruled on 2027-01-02. An empty package is legal while it is open.

**When to release.** `gz` weighs the finished work and the open repairs, and says when there is enough to release (operator, 2026-10-16). It recommends; the operator decides. Tracked as GitHub issue #1248.

**Tried from the files that ship** (operator, 2027-01-01: *"yes, approve"*; not built). `verification` installs them fresh, upgrades from the version before, and follows the instructions as written (1012 9.10).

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
| `changes` | what is different for a user | text | yes | 15289 10.68 | **ruled, not built** |
| `known_errors` | problems shipped, with any way round | list | or *none* | 15289 9.3 | **ruled, not built** |
| `files` | each file released, with its checksum | list | yes | 32675 6.3.5.3 | **ruled, not built** |
| `evidence` | the full test run and the trials | list | yes | 15289 9.3 | **ruled, not built** |
| `words` | the operator's words | text | yes | 15288 6.3.5.3 | **ruled, not built** |

`delivered_by` was ruled (RM 254, 399; the contract's own diagram) and is missing from the later list at RM 813.

## Retirement record

Something a user could rely on, taken out of service for good: what, why, and what to use in its place.

- **In the standards:** Disposal record (15289 9.3); user notification (15289 10.68); disposal (14764 7.2.4, 12207 6.4.14.3). **Kind:** record and notice.
- **Id:** `RET-nnnn-<slug>`. **Kept in:** the ledger.
- **States:** announced, then retired.
- **Approved by:** operator.
- **Ends when:** the release that removes it.
- **Linked to:** names what replaces it and the promises it ends; shipped by a release.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `id` | its id | id | yes | 15289 9.2 | **ruled, not built** |
| `subject` | the one thing a user could rely on that goes away: a feature, a command or option, an API or file format in its old form, a kind of record, or support for something. Never a release, and never an outcome | id | yes | 15289 9.3 | **ruled, not built** |
| `reason` | why | text | yes | 15289 10.68 | **ruled, not built** |
| `replacement` | what to use, or *none* | text | yes | 14764 7.2.4 | **ruled, not built** |
| `ends` | the promises it ends, by id: outcomes and requirements | list | or *none* | 29148 6.6.2 | **ruled, not built** |
| `notice` | when users were told, and where | text | yes | 15289 10.68 | **ruled, not built** |
| `last_version` | the last version that has it | id | yes | ours | **ruled, not built** |
| `release` | the release that removes it | id | once retired | ours | **ruled, not built** |
| `kept` | what of its records is kept, where, and how it is still read | text | yes | 12207 6.4.14.3 | **ruled, not built** |
| `words` | the operator's words | text | yes | 15289 9.2 | **ruled, not built** |

Ruled 2027-01-01, and not built (operator: *"yes, approve group 4 with that granularity and the added link"*). **One record covers the smallest thing a user could rely on and would miss.** Several share one only when they have the same replacement and leave in the same release.

| What changes | A retirement record? |
|---|---|
| A feature, command or option is removed | yes |
| An API or file format changes so that old use breaks | yes: the old form is retired, and the new form is its replacement |
| Support ends for something, such as a Python version or an operating system | yes |
| An API gains something and old use still works | no; the release's `changes` say it |
| Code is rewritten inside, and nobody outside can tell | no |
| A requirement is replaced, and users see no difference | no; the catalog records it |

The catalog records the change of promise, and this records what the user loses; `ends` joins the two. Retiring behavior already shipped is a new outcome, by ruling. Decisions, outcomes and chores record their own end. The OBPI is the first to need this, with two records: the `gz obpi` commands, and OBPI briefs, which stop being written and stay readable.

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
