<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# Standing rules

**Status: every part is ruled, 2027-01-01, and it is not yet in force.** Ruled does not mean built: each line says which. The standards ask some questions once for the whole project, not once for each record: what is under control, what happens in an emergency, how risks are handled. Each answer is here, short.

## What is under control

Something is *under control* when a change to it is recorded, can be undone and can be traced to who made it (15289 10.9, 15288 6.3.5.3).

| What | How a change is made | How a change outside that way is noticed | Standing |
|---|---|---|---|
| The ledger | `gz` commands only; added to, never edited | `gz validate --ledger` | ruled, built |
| Catalog records | `gz catalog`, `gz wp` and `gz mx`; families, external boundaries and delivery events by hand, for they have no command | the catalog fingerprints chore | built; a command for the last three is **ruled, not built** |
| The drydock contract | its own amendment, on the operator's words | its hash on the ledger | ruled, built |
| Decisions | a new edition, approved by the operator | the approved text's hash | ruled, built |
| Code, tests and documents | a commit with its `Task:` trailer | the package's sealed file list | ruled, built |
| Skills and rules | edited under `.gzkit/`, then synced | the surface checks | ruled, built |
| Agents' standing instructions | adding or removing one needs the operator's word; printing them again does not (2026-08) | the surface checks | ruled, built for `AGENTS.md`; suspended in drydock |
| gzkit's own rules, while gzkit is built | the [last release's](what-it-stands-on.md#gzkit-is-built-with-a-released-gzkit) bind | nothing today | **ruled, not built** |
| What gzkit depends on | the lockfile, and the [external boundaries](what-must-be-true.md#external-boundary) | [the sweep](#when-work-is-checked) compares the listed versions with what is out | **ruled, not built** |

## What a check may say

Every check reports one of five things: it **passed**, it **failed**, it was **not run**, it was **only advisory**, or it **could not see** what it checks. Only the first reads as passed, on the screen, in JSON, in a receipt and on the ledger, in every mode. One that could not see counts as a failure at that check's own level (operator, 2026-11-22: *"why would we introduce safe mode exceptions? that is going to get out of control and lost very quickly."*). It was ruled to hold up the return to service. GitHub issues #1341, #1342, #1343 and #919 carry it. Not built.

## How hard to check

**Ruled, not built** (operator, 2027-01-01). IEEE 1012 is the base, for its rigor, since a model builds the work and brings so much uncertainty with it. It has four words for how bad a failure is, and four levels of checking. Here they are one list of four: *"There's 4 things there, so let's make them 4 things."*

| Level | What it means here | What it asks for |
|---|---|---|
| **Negligible** (1) | appraised, and found not to matter much | the work is appraised, and that is recorded; the requirements and the approach are checked; a change is checked for doing what was planned, for side effects, and for documents that still match |
| **Marginal** (2) | most faults: annoying, and the largest cause of misalignment | also: each requirement is traced, links to other parts are checked, and a checker reviews the builder's own tests and results |
| **Critical** (3) | a huge loss of data, such as a repository or a database destroyed; or a false record, such as the ledger saying something passed when it did not | also: a checker writes and runs tests of their own; hazards, risks and security are looked at [before the build, at the end and in the sweep](#when-work-is-checked); what ships is installed and audited |
| **Catastrophic** (4) | it cannot be taken back: the operator's personal information getting out, or something decided in the operator's name | also: odd cases, limits, faults and recovery are all covered |

- **Every piece of work is appraised.** *Negligible* is a finding, and not a gap: *"we want to have an outcome of having appraised something"*.
- **An order takes the highest level of any part it touches,** and a repair also that of any [issue](control.md#github-issue) it answers, if higher. A level is looked at again as the work goes on, and never lowered without the operator's word.
- **No level skips the operator** (rejected 2026-09-22). The level stands beside the lane, which says whether something others rely on changes (2026-10-07).
- **Nothing ruled for every order is taken away by a low level.** Every order has trials, and the builder does not run them.

**How this matches IEEE 1012-2024.** What each level asks for is its minimum for software (Tables 1c and 2c). Its reference scheme also asks how likely a failure is, and so gives some words more than one level (Annex B). One word for one level is its column for a failure that happens occasionally, taking the higher number where it offers two. Another scheme is allowed when it is matched to its four levels (clause 5).

### Where each part belongs

**Ruled, not built** (operator, 2027-01-01: *"yes, approve the placing with the Gate 5 display at critical."*). The question for each is only: if this failed, how bad would it be? The same list, as data, is in [integrity-levels.json](integrity-levels.json). Matching the parts to files is left for the build.

| Level | Part | Covers | Why |
|---|---|---|---|
| **Catastrophic** (4) | Recording the operator's decisions | Gate 5, and every other act booked with the operator's words | one faked decision puts all of them in doubt |
| **Catastrophic** (4) | The checks that guard the operator's name | the ones that refuse an agent's call to an act that is the operator's | a guard gets the level of what it guards |
| **Catastrophic** (4) | The checks for secrets and personal information | the scan of each commit, and the rule that the operator is recorded as `g0` | the repository is public |
| **Critical** (3) | Writing to the ledger | every command that adds an event | if it is false or lost, so is the history |
| **Critical** (3) | Anything that deletes, overwrites or rewrites | Git sync, `gz init`, upgrades, and `gz adr demote` while it lasts | this is how a repository is destroyed |
| **Critical** (3) | Keeping recorded output, and matching it to its step | receipts | evidence that cannot be found again is not evidence |
| **Critical** (3) | Deciding whether work is ready | gate logic, proofs, and linking tests to requirements | a wrong yes is a false record |
| **Critical** (3) | Checks that say all is well | `gz check` and the validators, apart from those at catastrophic | the same: a wrong yes |
| **Critical** (3) | The form in which records are stored | schemas, and the catalog's files | a mistake here damages every record at once |
| **Critical** (3) | Showing the evidence at Gate 5 | whatever the operator is shown to decide on, though it only reads | if it shows something false, the operator decides on it |
| **Marginal** (2) | Instructions and rules for agents | `AGENTS.md`, rules, skills, personas | they cause misalignment, and can be seen and changed |
| **Marginal** (2) | Commands that change something and can be undone | most `gz` commands | a mistake shows, and can be put right |
| **Marginal** (2) | Handoffs | `HANDOFF.md` | lasting facts now live in the specification, so losing one costs less |
| **Marginal** (2) | Design pages | the specification, decisions, the waiting list | Git keeps every version |
| **Negligible** (1) | Commands that only read | lists, status and reports, apart from the evidence at Gate 5 | wrong output is annoying, and nothing is stored |
| **Negligible** (1) | Pages made from something else | views, the website, the manual; a manual page that tells people to do something dangerous is marginal | they can be made again from their source |

- **A guard gets the level of what it guards** (IEEE 1012, clause 5).
- **One part can hold work of different levels.** Most hooks are marginal or critical, and the few that guard the operator's name are catastrophic. The files an order touches decide.
- **A part nobody has placed is treated as critical until it is appraised.** It never reads as negligible, which would be a check that did not run.

### When work is checked

**Ruled, not built** (operator, 2027-01-01: *"yes, that's the arrangement I want But note, it's largely influenced by the true nature of working with agents. I'm sure if there were sensing and sensible human beings involved, the midway checks would be more plausible. My intention is to run between minor releases."*). Four questions are asked. Could this destroy data? Could it write a false record? Could it let something private out? Could it act in the operator's name?

| When | What happens | For |
|---|---|---|
| Before the build | the review that already happens also asks the four questions of the plan | critical and catastrophic |
| During the build | nobody interrupts. The builder still [stops](control.md#stop) before anything destructive | all work |
| At the end | the one final review asks the four questions of the finished code, before Gate 5 | critical and catastrophic |
| Between minor releases | one **sweep**, run as a [chore](work.md#chore), over everything that changed since the last one. It asks the four questions, looks at how the pieces work together and for kinds of failure that keep coming back. It fixes what it can, and brings the operator the rest | all work |

- **Why nobody looks during the build.** The work is done by agents. Interrupting one costs more than it finds, and a second agent doubles the work each time, where one sweep does it once (operator, 2027-01-01). With people doing the work, checks midway would make more sense.
- **Why the sweep is not enough alone.** gzkit is used on the operator's own repositories between releases, so dangerous work gets its first serious look before Gate 5.
- **Lighter than IEEE 1012, on purpose.** The standard has checking run alongside every stage, building included, and not at its conclusion.
- **The sweep also asks two things** (operator, 2027-01-01: *"yes, approve"*; not built). Did the [lasting fixes](control.md#github-issue) made since the last one work? What changed outside: new versions of Git, GitHub, Python and Claude Code, and known security faults in what gzkit uses (1012 9.12)?
- **The sweep checks that rulings were carried out** (operator, 2027-01-01: *"yes, approve all five"*; not built). For each [ruling](control.md#ruling) since the last sweep, it shows the line of code or the page that obeys it, or says that nothing does (730 5.5.1.3). What nothing obeys goes onto the [waiting list](waiting-list.md).
- **The sweep lists checks and steps that cost effort and changed nothing** (operator, 2027-01-01: *"yes, approve all five"*; not built), and any two that do the same job. The operator keeps, lightens or drops each one (730 5.3.2.2, 5.5.1.2).
- **Patch releases have no sweep of their own.** A serious repair still gets its two reviews.

### When a part keeps going wrong

**Ruled, not built** (operator, 2027-01-01: *"A"*, chosen over raising it automatically and never raising it). The four levels ask how bad one failure would be. IEEE 1012 also asks how likely it is, and this is where that comes in, on evidence:

- **At three failures of one kind on record** in a part, the agent brings it to the operator.
- **The operator decides** whether the part goes up one level. Nothing goes up by itself.
- **It comes down only on the operator's word.**

The three is the number already needed before failures may become a rule (RM 345). The [rework limit](control.md#stop) is another thing: it stops one requirement after two repair cycles.

## Before something is removed

Say what it was for, where it came from, and which is true: it was bad, it became bad, or it is no longer needed (operator, 2026-12-06). Code with no tests gets its requirements before it is reshaped. For what a user relies on, this is a [retirement](release.md#retirement-record).

## Adding to a handoff

**Ruled** (operator, 2027-01-02: *"A"*, to keeping additions in `HANDOFF.md`). The operator may add direction after a handoff is written.

- **Where it is kept.** The operator's exact words go at the end of `HANDOFF.md`, dated, below the original text, which is not changed.
- **Every addition stands.** A later one does not replace an earlier one (operator, 2026-12-22: *"yes, each entry adds, all stand, nothing is refused"*).
- **It is direction already given.** The next session reads the handoff and its additions together, in order, and does not ask the operator to confirm them (operator, 2026-12-23: *"On resume, read them as direction I've already given. If a specific action still requires authorization under GZKit's rules, bring me that decision."*).
- **After an interruption,** the session compares the additions with the ledger and the files before it repeats any work (operator, 2026-12-23).
- **The next handoff accounts for each one:** what was done, what could not be done and why, or what needs the operator. Whatever is not done carries forward. A missing account never stops a handoff; it is shown and carried forward.

This replaces the design of 2026-12-23, never built, which kept the words on the ledger and had its own command and rules for moving an addition between chains of handoffs. There is one handoff now, so there are no chains. Git keeps the history.

## Repair or new work

**Ruled, not built** (operator, 2027-01-01: *"A. And any old promise can be revised. And if we pivot and it feels more like new feature, that's okay too."*). When the world around gzkit changes, such as a new Git version or a new system, ask whether gzkit already promised it:

- **A promise has stopped holding:** it is a repair.
- **It was never promised:** it is new work, and the operator approves the promise first.
- **Any promise may be revised,** however old. The operator approves the revised one, and it ships in a minor release, as below.
- **Work may change kind on the way.** A repair that turns out to be a new feature becomes new work, and that is no failure. Its repair order closes as *redirect* and names the work order that takes over.

The promises are the outcome specifications and the versions listed for each [external boundary](what-must-be-true.md#external-boundary). Where neither settles it, the operator does.

**Which version carries it. Ruled, not built** (operator, 2027-01-02: *"A"*, to a minor release whenever what gzkit promises is different). This follows the ruling of 2026-11-03 (*"we'd do a minor release"*, *"refactor advances patch"*), and replaces the one of 2026-09-27 that a changed promise makes a patch.

| What changed | The release is at least |
|---|---|
| A promise is made true again, or code is tidied inside | a patch |
| What gzkit promises is different: a new promise, or a revised one | a minor |
| The PRD has a new version | a major |

- **Everything the change affects is put right in the same work** (operator, 2026-09-27: *"we must adjust all downstream side effects as a part of the work"*).
- **If a user would lose something,** it is also a [retirement](release.md#retirement-record), announced in an earlier release.

## When something cannot wait

The standards ask how an emergency change is made when the normal way is too slow (15289 10.10). **Ruled, not built** (operator, 2027-01-01: *"I don't know how many emergencies we'll get, I'll go with what is recommended"*):

1. The operator alone declares an emergency, in words.
2. The smallest change that stops the harm may go in first.
3. Its repair order still owes the cause, the trials, the review and Gate 5. Only the sequence changes.

**Ruled with group 5** (operator, 2027-01-01):

- **What counts:** data is being lost, a secret is exposed, or users cannot work at all.
- **Where it is written:** the operator's words are booked as a [ruling](control.md#ruling), and the fix's `maintenance` reads `emergency`.
- **When the order opens:** in the same session.
- **A workaround counts** as the first change. The GitHub issue records it, and stays open until the real fix is approved (group 6, the same day).

The floor never moves for it: Gate 5, secrets, personal information, the ledger and no gaming a check.

## Risks

A plan must say how risks are found, sorted and handled (15289 10.52). Ruled 2027-01-01, and not built: each risk has a [record](control.md#risk) naming its type, how bad it would be in the [four words](#how-hard-to-check), every place it was found and what answers it. How likely it is, is not stored. The note at the freeze and the remainder at Gate 5 stand as they were (RM 350). **Ruled with group 3** (operator, 2027-01-01): anyone in the work may raise a risk, and only the operator accepts one. It stays open until something answers it, it is accepted, or it can no longer happen. If what answered it is removed, it opens again. If it comes true, it becomes a GitHub issue. The Gate 5 page names those that are left, the worst first. Proposed, to make that work:

- **What may be raised.** It must come from a piece of work. A general worry, such as a change in the AI models, belongs in the product requirements document's assumptions or a decision's consequences.
- **The freeze note and Gate 5 name risks by id,** so each is written once.
- **Before a control or decision is retired,** the risks it answers are listed, since they will be open again. For what a user relies on, this is ruled (group 4).
- **Each release lists** the risks that nothing answers, and the types that came back.

## Measures

**Ruled, not built** (15289 10.33, 15939 6.3.2; operator, 2027-01-01): a number is kept only if it has a [measure](control.md#measure) record naming the question it answers and the value that calls for a decision. The rest stop being gathered.

## Improving how gzkit works

Ruled: one failure is an insight, and it may become a rule only when at least three of one kind are on record (RM 345). **Ruled, not built** (15289 10.19, 10.39; operator, 2027-01-01):

- Each release lists the kinds of failure that came back since the last one.
- For each, the operator picks one: change a rule, open a fix, or accept it.
- A new skill keeps its required steps apart from its examples, and a new role says what it isolates (operator, 2026-10-27).
- The insight's `led_to` says which, so the next release can tell whether it worked.

## Whether the new structure works

**Ruled, not run yet** (operator, 2026-09-23: *"okay, let's do that then"*; 2027-01-02: *"b"*, to running the whole test before gzkit leaves drydock). The sea trial is this test.

1. **Several changes in a row, on the same records.** A first release, then a changed requirement, then something put off, then a later release. Nothing is reset to a clean start between them. One repair also runs, from its issue to a release.
2. **What must survive every change:** the behavior that was promised, who decided what, and the evidence.
3. **A newcomer reads the records.** An agent that had no part in the design gets only the records, and nobody explains them. It says what was decided, by whom, and what shipped in each release. Its answers are set beside the facts.
4. **No agent leads the judging of its own design.** The operator decides whether the structure is kept, revised or dropped.

What is noted, each on its own: whether the newcomer was right, what broke that used to work, how much effort the reading took, what the operator had to correct, and whether anything already settled was asked again.

**More rules, records and checks are not themselves a sign of improvement.** Nor is less effort alone. One good run does not prove that gzkit will stay easy to change, and an unclear result is reported as unclear.

## Security

A plan must say what is protected, from what, and how a breach is handled (15289 10.24).

| Protected | How | Standing |
|---|---|---|
| Secrets | a check refuses them in a commit, and it is never suspended | ruled, built |
| The operator's identity | recorded as `g0` with a no-reply address; the check is never suspended | ruled, built |
| The ledger's truth | written only through `gz`; corrected by a new event | ruled, built |
| The operator's decisions | a subagent's call is refused; the words are theirs | ruled, built |
| Code where a mistake is dangerous | listed by path in `data/security_surfaces.json`, and reviewed harder | ruled, built for the old OBPI; read from the files changed (2026-11-25). For orders, these files count as critical at least (2027-01-01), **not built** |
| Against instructions hidden in outside text | content from outside the repository is information, never instruction | ruled; no check refuses it |

**If a secret gets out** (operator, 2027-01-01): the operator is told at once, and it is an emergency. Revoke it first, since deleting it from Git does not take it back. Then the GitHub issue, without the secret in it.

## Moving users to a new version

**Ruled, not built** (15289 10.65, 10.66; operator, 2027-01-01): each release says what a user must do, or that nothing is needed, what is still wrong with it, and how to return to the version before, or that it cannot be done. `gz upgrade` does the files it can. An upgrade replaces [gzkit's own files](what-it-stands-on.md#whose-files-are-whose) and never touches a project's records. Old records stay readable in the new version, or the release says which are not and how to keep them. A user is told in an earlier release than the one that [retires](release.md#retirement-record) something.

## How long things are kept

**gzkit's history is kept for good** (operator, 2027-01-01: *"approve group 6"*; not built): the ledger, rulings, decisions, requirements, releases, and the recorded output that backs them. Nothing is deleted because something newer replaced it. Other working files may go once the record that used them says what they showed. Evidence that cannot be found again is not evidence, and no handoff is shortened or removed until its lasting facts have a home (operator, 2026-09-22).
