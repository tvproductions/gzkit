<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# Work

**Status: every part is ruled, 2027-01-01, and it is not yet in force.** Ruled does not mean built: each line says which. The packages, orders and tasks that build something new or restore something, and the chores that repeat. [Common content, sources and how to read a field](README.md) apply to every record here. The names are defined in [the requirements model § 13](../ieee/requirements-model.md#13-the-taxonomy-the-one-home).

[Feature package](#feature-package-record) · [Work package](#work-package-record) · [Repair package](#repair-package-record) · [Return to service package](#return-to-service-package-record) · [Order: work order and repair order](#order-work-order-and-repair-order) · [Task](#task-record) · [Chore](#chore) · [Chore run](#chore-run)

## Feature package record

The story of why some outcomes belong together, and whether they were worth it.

- **In the standards:** Project definition with expected goals (15288 6.2.3.3). **Kind:** plan.
- **Id:** `FP-nnnn-<slug>`. **Kept in:** `data/catalog/feature_packages.json`.
- **States:** `draft → live → closed`. It leaves draft once every outcome is admitted.
- **Approved by:** operator.
- **Ends when:** the operator attests its value against the measure.
- **Linked to:** lists outcomes; binds no work and no release.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `id` | its id | id | yes | 15289 9.2 | **ruled, not built** |
| `story` | why these outcomes belong together | text | yes | 15288 6.2.3.3 | **ruled, not built** |
| `outcomes` | the outcomes, each in one feature package at most | list | yes | 15288 6.2.3.3 | **ruled, not built** |
| `value` | what it is worth, and to whom | text | yes | 15288 6.2.3.3 | **ruled, not built** |
| `measure` | how that value will be seen, and when | text | yes | 15288 6.2.3.3 | **ruled, not built** |
| `decisions` | decisions it raised | list | may be empty | ours | **ruled, not built** |
| `alias` | the pool entry it came from, `ADR-pool.<slug>` | id | when it came from one | ours | **ruled, not built** |
| `words` | the operator's words, with `g0`, that it delivered its value | text | at close | 15289 9.2 | **ruled, not built** |

## Work package record

A container for the orders that build something new.

- **In the standards:** Project plan (15289 10.42, 16326 7.3.1). **The word differs:** in the standards a work package is the smallest planned unit (24765 3.4607), nearest our *order*. **Kind:** plan.
- **Id:** `WP-nnnn-<slug>`. **Kept in:** `data/catalog/work_packages.json`.
- **States:** `initiated → closed`.
- **Approved by:** operator.
- **Ends when:** the operator's own act, on the account; no Gate 5.
- **Linked to:** lists work orders.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `id` | its id | id | yes | 15289 9.2 | ruled, built |
| `goal` | what it will deliver, and why now | text | yes | 16326 7.3.1 | **ruled, not built** |
| `orders` | the work orders it groups, in the order they should run; an order is in one package at most | list | may be empty | ours | **ruled, not built** |
| `comes_first` | which order must finish before which, and why | list | may be empty | ours | **ruled, not built** |
| `scope_includes` | what it covers | list | yes | 16326 7.3.1 | **ruled, not built** |
| `scope_excludes` | what it leaves alone | list | yes | 16326 7.3.1 | **ruled, not built** |
| `assumptions` | why these orders belong together, and what that takes to be true | list | may be empty | 16326 7.3.1 | **ruled, not built** |
| `done_when` | what must be true to close it, beyond every order being closed and accounted for | list | or *none* | 16326 6.2.2 | **ruled, not built** |
| `initial_conditions` | what must be switched off first | text | or `NA` | ours | ruled, built |
| `procedure` | the plan of its orders | text | or `NA` | 15289 7.3 | ruled, built |
| `test_and_inspection` | the trials of the package as a whole, if it has any beyond its orders' | text | or `NA` | 15289 10.32 | ruled, built |
| `system_restoration` | how everything switched off is put back and tested | text | or `NA` | 15289 10.32 | ruled, built |
| `alterations` | planned changes of shape, each an alteration record | list | may be empty | 14764 6.2.7 | ruled, built |
| `departures` | accepted shortfalls, each a departure record | list | may be empty | 15288 6.3.5.3 | ruled, built |
| `evidence` | receipts, commits and paths; built as `oqe` | list | yes, from the opening | 15289 9.1 | ruled, built |
| `charge` | the operator's words opening it | text | yes | 16326 7.2 | ruled, built |
| `changes` | its revisions, kept as events | list | may be empty | 16326 7.2 | ruled, built |
| `account` | at the close: each order's result, and where unfinished work went. It also says what the whole system now is, how this piece fits, and what became heavier | list | at close | ours | **ruled, not built** |
| `extended_by` | the packages that extend it | list | may be empty | ours | **ruled, not built** |

**A package names no outcomes** (operator, 2027-01-02: *"Packages are there to aggregate, organize, and group orders. And so the outcomes sit with the orders and not the packages."*). This replaces the ruling of 2026-11-22 that a package declares a list of them. As built it still names one `outcome`, which goes, and it has no scope. The four sections, evidence, alterations and departures were ruled for both kinds of package (RP-0005, 2026-10-28). Priority among requirements is settled here, by the sequence it gives its orders. **Not there yet:** its close still asks for a Gate 5 decision, and the older five states still run on a package with no order (contract lines 3113 and RM § 13.4). Both go at step 6.

## Repair package record

A container for the orders that restore something.

- **In the standards:** Maintenance plan for one body of work (15289 10.31), with the steps of a maintenance procedure (15289 10.32). **Kind:** plan.
- **Id:** `RP-nnnn-<slug>`. **Kept in:** `data/catalog/work_packages.json`.
- **States:** `initiated → closed`.
- **Approved by:** operator.
- **Ends when:** the operator's own act, on a reading of each order's final inspection and Gate 5.
- **Linked to:** lists repair orders and the issues they answer.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `id` | its id | id | yes | 15289 9.2 | ruled, built |
| `goal` | what will work again | text | yes | 15289 10.31 | **ruled, not built** |
| `issues` | the problems it carries, each in one package | list | yes | 14764 6.2.1 | ruled, built |
| `orders` | the repair orders it groups, in the order they should run; an order is in one package at most | list | may be empty | ours | **ruled, not built** |
| `comes_first` | which order must finish before which, and why | list | may be empty | ours | **ruled, not built** |
| `modules` | the files it may change | list | yes | 14764 6.2.7 | ruled, built |
| `scope_excludes` | what it leaves alone | list | yes | 15289 7.3 | **ruled, not built** |
| `initial_conditions` | what must be switched off first | text | or `NA` | ours | ruled, built |
| `procedure` | the plan of its orders | text | or `NA` | 15289 7.3 | ruled, built |
| `test_and_inspection` | the trials of the package as a whole, if it has any beyond its orders' | text | or `NA` | 15289 10.32 | ruled, built |
| `system_restoration` | how everything switched off is put back and tested | text | or `NA` | 15289 10.32 | ruled, built |
| `alterations` | planned changes of shape | list | may be empty | 14764 6.2.7 | ruled, built |
| `departures` | accepted shortfalls | list | may be empty | 15288 6.3.5.3 | ruled, built |
| `evidence` | receipts, commits and paths; built as `oqe` | list | yes, from the opening | 15289 9.1 | ruled, built |
| `lane` | whether it changes something others rely on, such as a command or a file format: `heavy` when it does. It does not say how hard to check; that is the order's `level`: `lite`, `heavy` | choice | yes | ours | ruled, built |
| `extended_by` | the packages that extend it | list | may be empty | ours | **ruled, not built** |
| `account` | at the close: each order's Gate 5 decision, each alteration as the change it became, the departures still open and the residual risk. It also says what the whole system now is, how this piece fits, and what became heavier | list | at close | ours | ruled, built |

Evidence is ruled to be required from the opening. Of the 16 stored packages, 15 hold none and 11 name no issue.

## Return to service package record

One period out of service: why, and what ends it.

- **In the standards:** Maintenance plan (15289 10.31); restoring a failed system to operation (12207 6.4.13.3). **Kind:** plan.
- **Id:** `RTS-nnnn-<slug>`. **Kept in:** `data/catalog/return_to_service.json`.
- **States:** open while out of service, then closed.
- **Approved by:** operator.
- **Ends when:** the operator's return-to-service words, which ratify the handback.
- **Linked to:** carries repair and work packages.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `id` | its id | id | yes | 15289 9.2 | ruled, built |
| `why` | why service stopped | text | yes | 15289 7.3 | ruled, built |
| `specification` | the contract written for an incident, or the check level, C or D, of a scheduled check | group | yes | 15289 10.31 | ruled, built |
| `packages` | the packages it carries | list | yes | ours | ruled, built |
| `measure` | what must be true to return to service | list | yes | 15289 10.31 | **ruled, not built** |
| `handback` | at the close: what was done, every open line with its holder and the event it is due by, each order's Gate 5 decision, each package closed or carried, the tag-out log, empty, the departures accepted, known debt and the suspended rules restored. An empty list says *none* | list | at close | 15289 7.6 | **ruled, not built** |

The list of packages need not all be closed at the return: one whose remaining lines are all due later stays open to hold them, and the handback names each.

## Order: work order and repair order

The unit that is frozen, built, reviewed, tried, and decided by the operator.

- **In the standards:** An agreement to do stated work (15289 10.12, 15288 6.1.1.3) with a plan (15289 7.3). **Kind:** plan.
- **Id:** `WO-nnnn-<slug>`, `RO-nnnn-<slug>`. **Kept in:** `data/catalog/orders.json`; its moves on the ledger.
- **States:** `opened → frozen → commenced → ready → closed`; *continue* goes from `ready` back to `commenced`. Also `opened → closed`: a *terminate*, or a *proceed* on work already landed.
- **Approved by:** operator.
- **Ends when:** Gate 5, on the operator's words. In normal service a repair order at negligible or marginal closes on an independent reviewer's confirmation; one at critical or catastrophic needs Gate 5.
- **Linked to:** listed by one package at most, and by a release; binds requirements; lists its tasks and trials; has reviews and one final inspection.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `id` | its id, which also says its kind: `WO-` or `RO-` | id | yes | 15289 9.2 | ruled, built |
| `goal` | what will work, in one or two sentences; stored today as `purpose` | text | yes | 15289 7.3 | **ruled, not built** |
| `scope_includes` | what it may change or switch off | list | yes | 15289 10.12 | **ruled, not built** |
| `scope_excludes` | what it leaves alone, and the systems and versions it does not serve | list | yes | 15289 10.12 | **ruled, not built** |
| `requirements` | the ids it binds: requirements for a work order, fixes for a repair order | list | yes | 15289 10.12 | **ruled, not built** |
| `outcomes` | for a work order, the outcomes it works on, worked out from its requirements; each requirement is in one outcome | list | at the freeze | ours | **ruled, not built** |
| `tasks` | its tasks, in the order they run | list | may be empty | ours | **ruled, not built** |
| `trials` | its trials, each written out in full as a trial record. Together they show every requirement it binds | list | yes | 15289 10.12 | **ruled, not built** |
| `stops` | what halts this order until the operator rules; beside the standing stops is this page's reading | list | yes | 29119-3 7.2.7.14 | **ruled, not built** |
| `assumptions` | what it takes to be true, when the outcome's specification does not already say it | list | may be empty | 16326 7.3.1 | **ruled, not built** |
| `procedure` | the starting plan, which may change inside the scope | text | or `NA` | 15289 7.3 | ruled, built |
| `approved_fix` | the cause, what else is touched, the options with their risks, and the one chosen | group | repair order, at the freeze | 14764 6.2.1 | ruled, built |
| `approach` | for a work order, the ways it could be built, the risk of each, and the one chosen; it may say there was only one sensible way | group | work order, at the freeze | 14764 6.2.1, 15288 6.4.6.3 | **ruled, not built** |
| `risk_note` | how the evidence could pass and the work still be wrong; once risk records exist, a risk it names has one | text | at the freeze | ours | ruled, built |
| `review_receipt` | the review of its requirements, one by one, and of the set as a whole | id | at the freeze | 29148 5.2.6 | ruled, built |
| `baseline` | each requirement it binds, at its exact revision | list | at the freeze | 29148 6.6.2 | ruled, built |
| `modules` | the sealed list of files it may change | list | at the freeze | 14764 6.2.7 | ruled, built |
| `touches` | the parts of the system it touches, worked out from its files | list | at the freeze | ours | **ruled, not built** |
| `level` | how bad a failure in it would be, and so how hard it is checked: the highest level of any part it touches or, in a repair, of any issue it answers: `negligible`, `marginal`, `critical`, `catastrophic` | choice | at the freeze | ours | **ruled, not built** |
| `approved_alterations` | the planned changes of shape it may make | list | at the freeze, may be empty | 14764 6.2.7 | ruled, built |
| `declared_controls` | the controls it adds or changes | list | at the freeze, may be empty | ours | ruled, built |
| `no_isolation` | why nothing needed switching off | text | at commencement, when no tag is hung | ours | ruled, built |
| `carried_tags` | tags still hung, each with the GitHub issue that holds it | list | when marked ready, may be empty | ours | ruled, built |
| `readiness` | whether every condition was met. An order that a stopping exit ended is marked `ready` without it, and can never then *proceed* | yes/no | when marked ready | ours | ruled, built |
| `words` | the operator's words at each act that is theirs: opening, and the freeze of a repair order. A work order's freeze refuses them today | text | at each | 15289 9.2 | ruled, built |

Every order has its goal, scope, trials and stops before its freeze (operator, 2027-01-01: first for repair orders, then, with group 2, for both kinds). The same day's ruling refuses to mark **any** order `ready` until its trials pass. None is built. `approved_fix` and *continue* are built, and not yet committed or reviewed. The fields owed at the freeze, at commencement and when it is marked `ready` are on the ledger event for that move, not on the stored order. `aliases` is retired and still in the code. Who freezes it and who marks it `ready` is in [moves and roles](moves-and-roles.md). `approach` is what `approved_fix` is for a repair: the operator chooses how before the work. Where the choice is about the architecture, it becomes a [decision](what-must-be-true.md#architecture-decision) and this names it. It names nothing above it: what sits above lists what sits below, and an order can stand alone or move between packages, even half done (operator, 2027-01-01). A move takes its work, proofs, reviews and sealed file list with it, and the ledger says where it went and why. The code stores the package on the order today (DSC-0026).

**The promises it could break** (operator, 2027-01-01: *"yes, approve"*; not built). `gz` lists them from the files the order touches, before the freeze and at Gate 5, and the operator may ask for an old trial to be run again. Worked out, and not stored (1012 7.1, 9.13).

**Earlier lessons come first** (operator, 2027-01-01: *"yes, approve all five"*; not built). Before the approach or the fix is chosen, the order names the [insights](control.md#insight) that matter to it, or says *none found* (730 5.3.3.2).

**`ready` means it waits for the operator** (operator, 2027-01-01: *"approve group 6"*; not built). Only the operator's decision accepts an order. The code and the ledger call this state `accepted` today, and the ledger's old entries keep that word.

**Small enough for the operator to judge in one sitting at Gate 5** (operator, 2027-01-02; not built). See [how big a piece of work may be](moves-and-roles.md#how-big-a-piece-of-work-may-be).

**Outcomes sit with the order, and not with its package** (operator, 2027-01-02: *"Packages are there to aggregate, organize, and group orders. And so the outcomes sit with the orders and not the packages."*). They follow from its requirements, so nobody types them twice. What keeps an order from drifting is its own frozen requirements, scope and files.

An example, invented:

```json
{
  "id": "RO-0042-stamp-import",
  "goal": "The stamp generator imports again on every supported system.",
  "scope_includes": ["the stamp generator", "the hook that calls it"],
  "scope_excludes": ["every other generator", "Git older than 2.44"],
  "requirements": ["FIX-0042-stamp-import"],
  "tasks": ["TASK-000117-restore-the-path", "TASK-000118-restore-the-hook"],
  "trials": [
    {
      "id": "TRL-0042-import-from-a-fresh-clone",
      "objective": "A new user can commit straight after installing.",
      "shows": ["FIX-0042-stamp-import"],
      "given": "A fresh clone, with nothing installed.",
      "do": "Install gzkit and make one commit.",
      "expect": "The commit lands with its stamp, and no import error is printed.",
      "where": ["macOS, current Git", "Windows, current Git", "Linux, Git 2.44 and current"]
    }
  ],
  "stops": ["A caller outside the scope needs the old name."],
  "assumptions": ["No released version imports the old path."],
  "procedure": "Restore the path, then the hook. One commit for each task."
}
```

## Task record

One recorded action: one commit.

- **In the standards:** Implementation with its objective evidence (15288 6.4.7.3); completion criterion (16326 6.2.2). **The word differs:** in the standards a task is an action inside a process. **Kind:** record.
- **Id:** `TASK-nnnnnn-<slug>`. **Kept in:** the ledger.
- **States:** `started → completed`, or `blocked`, or `escalated`; or `dropped`, with the reason.
- **Approved by:** none; it runs inside an approved order.
- **Ends when:** its commit.
- **Linked to:** listed by one order; drives one requirement; has one maintenance record entry.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `id` | its id, named in the commit's `Task:` trailer | id | yes | 15289 9.2 | **ruled, not built** |
| `requirement` | the one requirement or fix it drives | id | yes | 29148 6.4.3.5 | **ruled, not built** |
| `done_when` | what will show it is done | text | yes | 16326 6.2.2 | **ruled, not built** |
| `verifies` | its (V) mark: the check the craftsman makes on their own work. An independent check is a review, never this | text | yes | ours | **ruled, not built** |
| `commit` | the commit, found by its `Task:` trailer and not stored twice | id | at completion | 15288 6.4.7.3 | ruled, built |
| `reason` | why it is blocked, or was given up | text | when blocked or dropped | ours | built |
| `agent` | the agent that reported it | id | yes | 15289 9.2 | built |
| `escalated_to` | who it was passed to, when the agent could not go on | text | when escalated | ours | built |

`done_when` is the *measure* ruled for a task, which had nowhere to be written. Who did it, and what was measured before and after, are on its maintenance record entry.

**Small enough for one fresh builder to finish in one go** (operator, 2027-01-02; not built). See [how big a piece of work may be](moves-and-roles.md#how-big-a-piece-of-work-may-be).

## Chore

Maintenance that repeats: what is checked, how often, and how far it may go.

- **In the standards:** Scheduled and preventive maintenance activity (15289 10.31, 14764 3.1.10). **Kind:** procedure.
- **Id:** its slug. **Kept in:** `.gzkit/chores/<slug>/`, and the chore registry.
- **States:** current, due, overdue or paused; worked out, never stored.
- **Approved by:** operator, once, when it is set up; not each run.
- **Ends when:** decommissioned, each of its files accounted for.
- **Linked to:** it fixes what its rung allows; a finding above its own level goes to a GitHub issue, sparingly and after talking with the operator; its repairs need no order.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `slug` | its name | id | yes | 15289 10.31 | built |
| `title` | what it does, in a few words | text | yes | 15289 10.31 | built |
| `class` | why it exists: `conformance`, `coherence`, `curation`, `mining`, `currency` | choice | yes | ours | ruled, built |
| `rung` | how far it may go: `observe`, `propose`, `repair`, `operator-only-repair` | choice | yes | ours | ruled, built |
| `staleness` | what makes it due, and after how long | group | yes | 15289 10.31 | ruled, built |
| `criteria` | the commands that decide pass or fail | list | yes | 15289 10.32 | built |
| `remediation` | what repair means for it | group | yes | 15289 10.32 | ruled, built |
| `non_authority` | what it must not touch, and why | text | yes | ours | ruled, built |
| `governing_rule` | the rule it serves, or none | text | yes | 15289 7.3 | ruled, built |
| `check_level` | the level of check it belongs to, A to D | choice | no | ours | ruled, built |
| `idempotent` | whether it is safe to run again | yes/no | yes | ours | ruled, built |
| `lane` | how heavily it is checked: `lite`, `medium`, `heavy` | choice | yes | ours | built |

A kind of work of its own, beside packages and orders (RM § 13.5).

**Ruled, and not in the registry yet:** the hunt for vibe-coded process (operator, 2026-10-25 and 27), which looks for known signs, each from a real case, such as a check with no stated purpose, or a *deferred to* that the other place does not carry; and a review of gzkit's rules when a new model arrives (2026-12-22). **Tests that break code on purpose** run only on settled code (operator, 2026-12-22).

**The sweep** (operator, 2027-01-01; not built) is a chore run between minor releases, over everything that changed since the last one. What it looks for is in [when work is checked](standing-rules.md#when-work-is-checked).

## Chore run

What one run of a chore found.

- **In the standards:** Test result record (15289 9.3); maintenance results (14764 6.1.9). **Kind:** record.
- **Id:** its chore and its time. **Kept in:** the ledger, one event for each run (operator, 2026-10-07); `proofs/CHORE-LOG.md` stays as the readable copy. Built in the log alone.
- **States:** none; it is a record of an event.
- **Approved by:** none.
- **Ends when:** never changed.
- **Linked to:** one chore; raises GitHub issues.

| Field | Holds | Type | Required | Standard | Standing |
|---|---|---|---|---|---|
| `chore` | the chore run | id | yes | 15289 9.3 | built |
| `when` | when it ran | text | yes | 15289 9.2 | built |
| `version` | the version of the chore | text | yes | 15289 9.3 | built |
| `status` | what it says about the run: passed or failed; or not run, advisory, or unable to see. Built with `PASS` and `FAIL` alone: `PASS`, `FAIL`, `not-run`, `advisory`, `not-observed` | choice | yes | 15289 9.3 | built |
| `results` | each criterion: the command, its exit code and what it printed | list | yes | 15289 9.3 | built |
| `commit` | the code it ran against | id | yes | 15289 10.61 | **ruled, not built** |
| `reports` | the GitHub issues it raised | list | or *none* | 14764 6.1.9 | **ruled, not built** |

A run is a ledger event and a finding is not.
