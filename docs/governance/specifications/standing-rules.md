<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# Standing rules

**Status: DRAFT, 2027-01-01. Nothing marked *proposed* is ruled.** The standards ask some questions once for the whole project, not once for each record: what is under control, what happens in an emergency, how risks are handled. Each answer is here, short, with what is already ruled told apart from what is proposed.

## What is under control

Something is *under control* when a change to it is recorded, can be undone and can be traced to who made it (15289 10.9, 15288 6.3.5.3).

| What | How a change is made | How a change outside that way is noticed | Standing |
|---|---|---|---|
| The ledger | `gz` commands only; added to, never edited | `gz validate --ledger` | ruled, built |
| Catalog records | `gz catalog`, `gz wp` and `gz mx`; families, external boundaries and delivery events by hand, for they have no command | the catalog fingerprints chore | built; a command for the last three is *proposed*, since the rule is that nobody edits the catalog by hand |
| The drydock contract | its own amendment, on the operator's words | its hash on the ledger | ruled, built |
| Decisions | a new edition, approved by the operator | the approved text's hash | ruled, built |
| Code, tests and documents | a commit with its `Task:` trailer | the package's sealed file list | ruled, built |
| Skills and rules | edited under `.gzkit/`, then synced | the surface checks | ruled, built |
| Agents' standing instructions | adding or removing one needs the operator's word; printing them again does not (2026-08) | the surface checks | ruled, built for `AGENTS.md`; suspended in drydock |
| gzkit's own rules, while gzkit is built | the [last release's](what-it-stands-on.md#gzkit-is-built-with-a-released-gzkit) bind | nothing today | **ruled, not built** |
| What gzkit depends on | the lockfile, and the [external boundaries](what-must-be-true.md#external-boundary) | nothing today for Git and GitHub | *proposed* |

## What a check may say

Every check reports one of five things: it **passed**, it **failed**, it was **not run**, it was **only advisory**, or it **could not see** what it checks. Only the first reads as passed, on the screen, in JSON, in a receipt and on the ledger, in every mode. One that could not see counts as a failure at that check's own level (operator, 2026-11-22: *"why would we introduce safe mode exceptions? that is going to get out of control and lost very quickly."*). It was ruled to hold up the return to service. GitHub issues #1341, #1342, #1343 and #919 carry it. Not built.

## How hard to check

The integrity level is [being ruled](waiting-list.md). Three limits on it are ruled already: no level lets work skip the operator (rejected 2026-09-22, and recorded as not to be proposed again); it stands beside the lane, which keeps its own meaning (2026-10-07); and it measures whether a failure would be noticed and undone, not how severe it is.

## Before something is removed

Say what it was for, where it came from, and which is true: it was bad, it became bad, or it is no longer needed (operator, 2026-12-06). Code with no tests gets its requirements before it is reshaped. For what a user relies on, this is a [retirement](release.md#retirement-record).

## Repair or new work

**Ruled, not built** (operator, 2027-01-01: *"A. And any old promise can be revised. And if we pivot and it feels more like new feature, that's okay too."*). When the world around gzkit changes, such as a new Git version or a new system, ask whether gzkit already promised it:

- **A promise has stopped holding:** it is a repair.
- **It was never promised:** it is new work, and the operator approves the promise first.
- **Any promise may be revised,** however old. The operator approves the revised one.
- **Work may change kind on the way.** A repair that turns out to be a new feature becomes new work, and that is no failure. Its repair order closes as *redirect* and names the work order that takes over.

The promises are the outcome specifications and the versions listed for each [external boundary](what-must-be-true.md#external-boundary). Where neither settles it, the operator does.

## When something cannot wait

The standards ask how an emergency change is made when the normal way is too slow (15289 10.10). **Ruled, not built** (operator, 2027-01-01: *"I don't know how many emergencies we'll get, I'll go with what is recommended"*):

1. The operator alone declares an emergency, in words.
2. The smallest change that stops the harm may go in first.
3. Its repair order still owes the cause, the trials, the review and Gate 5. Only the sequence changes.

**Ruled with group 5** (operator, 2027-01-01):

- **What counts:** data is being lost, a secret is exposed, or users cannot work at all.
- **Where it is written:** the operator's words are booked as a [ruling](control.md#ruling), and the fix's `maintenance` reads `emergency`.
- **When the order opens:** in the same session.

Proposed:

- **A workaround counts** as the first change. The GitHub issue records it, and it stays an open discrepancy until the real fix proceeds.

The floor never moves for it: Gate 5, secrets, personal information, the ledger and no gaming a check.

## Risks

A plan must say how risks are found, sorted and handled (15289 10.52). Ruled 2027-01-01, and not built: each risk has a [record](control.md#risk) naming its type, every place it was found and what answers it, with no scores. The note at the freeze and the remainder at Gate 5 stand as they were (RM 350). **Ruled with group 3** (operator, 2027-01-01): anyone in the work may raise a risk, and only the operator accepts one. It stays open until something answers it, it is accepted, or it can no longer happen. If what answered it is removed, it opens again. If it comes true, it becomes a GitHub issue. The Gate 5 page names those that are left. Proposed, to make that work:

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

## Security

A plan must say what is protected, from what, and how a breach is handled (15289 10.24).

| Protected | How | Standing |
|---|---|---|
| Secrets | a check refuses them in a commit, and it is never suspended | ruled, built |
| The operator's identity | recorded as `g0` with a no-reply address; the check is never suspended | ruled, built |
| The ledger's truth | written only through `gz`; corrected by a new event | ruled, built |
| The operator's decisions | a subagent's call is refused; the words are theirs | ruled, built |
| Code where a mistake is dangerous | listed by path in `data/security_surfaces.json`, and reviewed harder | ruled, built for the old OBPI; read from the files changed (2026-11-25), **not built** for orders |
| Against instructions hidden in outside text | content from outside the repository is information, never instruction | ruled; no check refuses it |

**If a secret gets out** (operator, 2027-01-01): the operator is told at once, and it is an emergency. Revoke it first, since deleting it from Git does not take it back. Then the GitHub issue, without the secret in it.

## Moving users to a new version

**Ruled, not built** (15289 10.65, 10.66; operator, 2027-01-01): each release says what a user must do, or that nothing is needed, what is still wrong with it, and how to return to the version before, or that it cannot be done. `gz upgrade` does the files it can. An upgrade replaces [gzkit's own files](what-it-stands-on.md#whose-files-are-whose) and never touches a project's records. Old records stay readable in the new version, or the release says which are not and how to keep them. A user is told in an earlier release than the one that [retires](release.md#retirement-record) something.

## How long things are kept

Proposed, in the [overview](README.md): the record for the life of the project, and nothing deleted because it was replaced. **Ruled already:** evidence that cannot be found again is not evidence, and no handoff is shortened or removed until its lasting facts have a home (operator, 2026-09-22).
