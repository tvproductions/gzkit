<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# Where gzkit is, and where it is heading

**Snapshot of 2027-01-02.** Read this page first. It says what gzkit is, how its parts fit together, what is decided and what is open. When the direction changes, it changes here first, under [Changes of direction](#changes-of-direction), with the date and the operator's words.

## What gzkit is for

Give one person control of software built by AI agents: clear intent, proof before acceptance, and a record of every decision. Its charter, and what the whole rests on, are in [What it stands on](what-it-stands-on.md).

## How the parts fit

**What sits above lists what sits below.** The small things can stand on their own. They are grouped when they serve one purpose, depend on each other, or must happen in a certain order. Any of them can be moved to another group.

```mermaid
flowchart TB
  subgraph why["Why, and how it is built"]
    PRD["Product requirements<br/>what you need"]
    ADR["ADR<br/>one architecture decision, no work"]
  end
  subgraph what["What must be true: the catalog"]
    OUT["Outcome<br/>something delivered"] --> REQ["Requirement<br/>with its own proof"]
  end
  subgraph group["What belongs together"]
    FP["Feature package<br/>why these outcomes go together"]
  end
  subgraph work["Work to deliver it"]
    PK["Work or repair package<br/>why these orders go together,<br/>what that assumes, what comes first"]
    PK --> ORD["Order<br/>built, tried, then decided by you"]
    ORD --> TASK["Task<br/>one commit"]
  end
  subgraph ship["When it ships"]
    CP["Campaign plan<br/>where the releases lead"] --> GZ["Release package<br/>one version"]
  end
  PRD -.-> OUT
  ADR -. governs .-> OUT
  FP --> OUT
  ORD -- must satisfy --> REQ
  GZ --> OUT
  GZ --> PK
```

What used to be one thing is now apart:

| Question | Answered by |
|---|---|
| What belongs together as a feature? | the feature package, over the catalog |
| How is the work organized? | the work package and its orders |
| When does it ship? | the release package |
| Where are the releases heading? | the campaign plan |

So an order can move between packages, even half done, and a package can wait for a later release. Neither changes what was promised.

## How it got here

An ADR was once tied to the release it was meant for, and the work was hung beneath it as OBPIs. An ADR should record one architecture decision. It was being used to hold a group of work together, because nothing else did. Since 2026-10-20 gzkit has been out of service while the three are pulled apart.

## Where things stand

The [specification](README.md) covers 52 kinds of record and 541 fields.

| Standing | Fields |
|---|---|
| Built | 313 |
| Ruled by the operator, not built | 228 |
| Proposed, waiting for a ruling | 0 |

It was ruled in six groups:

| Group | State |
|---|---|
| 1. What must be true | ruled |
| 2. Work and change | ruled |
| 3. Showing it works | ruled |
| 4. Release and retirement | ruled |
| 5. Learning and record keeping | ruled |
| Integrity levels, and what IEEE 1012 and 730 add | ruled |
| 6. Words and limits | ruled |

The specification is in force. Next: build what the exit and the sea trial need, in [the order the operator approved](../harbor-pilotage-candidate-2026-10-15.md#what-is-built-and-in-what-order), then return to service. The rest of what is ruled is built after that, through the new pipeline. That is half the goal. The other half is moving the old work over, and then the operator decides what remains (2026-12-18).

## Decided, and not yet in the specification

**52 of the operator's decisions had never reached these pages, or only in part. 51 are now in, and one is replaced.** None is left to talk about. The [waiting list](waiting-list.md) still holds the loose ends.

## Changes of direction

Newest first. Anything that moves the design belongs here, however small it looks.

| Date | What changed | The operator's words |
|---|---|---|
| 2027-01-02 | **The order of building is set.** The drydock builds what its steps and the sea trial need, and the rest waits for normal service. The work order pipeline is delivered as its own skill and tools | *"A"*; *"we're not running the pipeline from the temporary agents, that requires the skill and tools."* |
| 2027-01-02 | **The specification is in force.** gzkit is built from it, and it wins over older design pages | *"yes"* |
| 2027-01-02 | **An outcome may be withdrawn once no open order is working on it.** This replaces the ruling of 2026-12-23 that its package closes first | *"A"* |
| 2027-01-02 | **The campaign plan is a short record of its own:** the goal, the waypoints and the order of the abilities and releases that lead there. It holds no work | *"A"*; earlier, *"a campaign focuses these abilities for specified goals"* |
| 2027-01-02 | **The sea trial runs several changes in a row,** and an agent that had no part in the design reads the records cold. All of it comes before gzkit leaves drydock, so the trial is longer than one piece of work and one repair | *"b"*; earlier, *"okay, let's do that then"* |
| 2027-01-02 | **What the operator adds to a handoff is kept in `HANDOFF.md`,** as direction already given. This replaces the design of 2026-12-23, with its own command and ledger entries | *"A"*; earlier, *"On resume, read them as direction I've already given."* |
| 2027-01-02 | **A changed promise ships in a minor release.** A patch only makes a promise true again or tidies the inside. This replaces the ruling of 2026-09-27 that it makes a patch | *"A"*; earlier, *"we'd do a minor release"* |
| 2027-01-02 | **Outcomes sit with orders, and not with work packages.** A package only groups orders. This replaces the ruling of 2026-11-22 that a package declares a list of outcomes | *"Packages are there to aggregate, organize, and group orders. And so the outcomes sit with the orders and not the packages."* |
| 2027-01-02 | **The size of work is judged by two questions before the freeze:** can one builder finish each task in one go, and can the operator judge the order in one sitting. The OBPI's measurements are kept and re-evaluated on real orders | *"task scoping remains a challenge that we have to get to grips with"* |
| 2027-01-01 | **The OBPI pipeline is replicated in full for work orders.** These pages add to it and do not replace it, so the reviews of each task stay | *"we're going to fully replicate for work orders the OBPI pipeline. So that's given work."*; *"Easily the most effective and valuable part of gzkit prior to the dry dock was the OBPI pipeline."* |
| 2027-01-01 | **The final reviewer of a work order is Codex,** so that Claude does not check Claude. A fresh Claude stands in only when Codex cannot be reached | *"A"* |
| 2027-01-01 | **Every work order needs the operator, at every level.** It runs the OBPI pipeline, adapted, which always waited for them. That was ruled in November, and these pages had said only that a pipeline carries over | *"work orders will have a ported obpi pipeline working - that always required my attention - by design"* |
| 2027-01-01 | **The operator tries the work before approving it,** where there is something to run, and what they saw is recorded. Until now they were only shown a command | *"okay, A"* |
| 2027-01-01 | **The five gates stay, as five questions every order answers:** intent, tests, documentation, behavior and the operator's decision. They were written for ADRs, and had been left behind when work moved to orders | *"yes, keep all five gates as the five questions"* |
| 2027-01-01 | **Every part of the specification is ruled.** With the last group: serious repairs come to the operator and ordinary ones close on a reviewer, the drydock's review limits stay, and an order that waits for the operator is called `ready` | *"approve group 6"* |
| 2027-01-01 | **The sweep checks that rulings were carried out,** with four more things taken from IEEE 730. It was evaluated the same day | *"yes, approve all five"* |
| 2027-01-01 | **The last eleven things taken from IEEE 1012.** Among them: the first review confirms the level, recorded output goes into Git, and the sweep asks what changed outside | *"yes, approve"* |
| 2027-01-01 | **A handoff hunts for decisions that were missed.** It reads the session's transcript again, and each missed decision is recorded with what caught it, and reported. These habits were left behind when gzkit took up the airlineops-next way earlier the same day | *"everything that Airline Ops Next does to capture and report on missed prior decisions didn't seem to get included"* |
| 2027-01-01 | **Nobody checks work while it is being built.** Serious work is asked four questions before the build and at the end, and one sweep runs between minor releases. This is lighter than IEEE 1012 on purpose, because agents do the work | *"it's largely influenced by the true nature of working with agents"*; *"My intention is to run between minor releases."* |
| 2027-01-01 | **IEEE 730 gets its own evaluation,** once what IEEE 1012 asks for is settled | *"overall we don't want to skip 730"* |
| 2027-01-01 | **A risk says how bad it would be,** in the same four words. How likely it is, is not stored | *"A"* |
| 2027-01-01 | **A GitHub issue says how bad it is,** in the same four words. This replaces the ruling of 2026-11-25 against a grade. How soon it is fixed is still not stored | *"i select A"* |
| 2027-01-01 | **A part that keeps going wrong can go up a level.** At three failures of one kind the agent brings it to the operator, who decides | *"A"* |
| 2027-01-01 | **Each part of gzkit has an [integrity level](standing-rules.md#where-each-part-belongs).** A guard gets the level of what it guards, and a part nobody has placed counts as critical | *"yes, approve the placing with the Gate 5 display at critical."* |
| 2027-01-01 | **Design no longer rides on the handoff.** It lives in the specification, what is missing waits on one list, and a handoff accounts for every item of the last one | *"broad and useful work that we design together is routinely discarded because it doesn't survive a session"*; *"yes, switch gzkit to the airlineops-next handoff way"* |
| 2027-01-01 | **How hard an order is checked depends on how bad a failure would be:** negligible, marginal, critical or catastrophic, one list of four, on IEEE 1012's own names. Earlier rulings against severity, risk scores and checks during the work are open again, since IEEE 1012 had not been worked in | *"we didn't have IEEE 1012 worked in, so my rulings were premature"*; *"A"*; *"There's 4 things there, so let's make them 4 things."* |
| 2027-01-01 | **A ruling shows whether it was carried out**, and keeps the question with the answer. A reviewer may approve a requirement's wording; only the operator its meaning | *"approve"* (group 5) |
| 2027-01-01 | **Nothing a user relies on goes without warning.** A retirement covers one thing a user would miss, names the promises it ends, and is announced in an earlier release | *"yes, approve group 4 with that granularity and the added link"* |
| 2027-01-01 | **Fields are dropped from use, not from tidiness.** What the standards suggested stays in until real work shows it is not needed. Four fields dropped earlier the same day went back. The agent that builds does not run its own trials | *"yes, keep all 29 and put the group 2 fields back"* |
| 2027-01-01 | **An order can change while it is being built**, except for its requirements. A repair that becomes a new feature hands over to a work order. A risk names every place it was found, including GitHub issues | *"yes, approve group 2 with the drops and the risk change"* |
| 2027-01-01 | **Links run from the top down.** A package lists its orders. The catalog keeps its own links, since its entries never move. The records had each order naming its package. That was approved in passing on 2026-11-05, as one clause of another question, and never put as a choice | *"things up top list the things down below, and the atomic things can actually live independently if needed"*; *"leave the catalog's links as they are"* |
| 2027-01-01 | A package says why its orders belong together and what that assumes | *"those assumptions are really important to the importance of the bundle"* |
| 2027-01-01 | A broken promise is a repair; a new one is new work. Any promise can be revised | *"A. And any old promise can be revised. And if we pivot and it feels more like new feature, that's okay too."* |
| 2027-01-01 | A proof lasts until its requirement changes | *"A"* |
| 2027-01-01 | Each risk has a record, with a type and no scores | *"yes, add the risk record in that form"* |

## What to read next

0. [What it stands on](what-it-stands-on.md): the charter, the doctrine and what worked.
1. [Work](work.md): packages, orders and tasks. Ruled.
2. [What must be true](what-must-be-true.md): outcomes and requirements. Ruled.
3. [Standing rules](standing-rules.md): emergencies, risks, and repair or new work.
