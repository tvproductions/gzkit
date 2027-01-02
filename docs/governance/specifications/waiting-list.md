<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# Decided, and missing from the specification

**Status: 2027-01-02. 52 things the operator decided or worked out had never reached the specification, or only in part. 47 are now in, 1 is replaced, and 4 wait.** Being in the specification does not mean being built: each page says what is built. Nothing leaves this list by being forgotten. An item goes when it is in the specification, or when the operator turns it down, and the [last table](#closed) then says which.

It was found by reading every recorded ruling from August 2026 on, the research runs, the IEEE series, the repair packages and the pool, and asking what had been left out. Each quotation was checked against its source. That a thing is missing is each reader's finding, and is checked again when the item is taken up. The five reports, with file and line for each finding, are in [the research folder](../../rnd/lost-decisions-2027-01-01/README.md).

- **Put back:** the decision is clear. It goes into the specification, and the operator is told.
- **Talk first:** the operator asked for a discussion, two decisions disagree, or something ruled since has changed the question.

## What the whole thing stands on

| No. | Decision | What it says | The operator's words | When | In the specification | Next |
|---|---|---|---|---|---|---|
| 7 | **The test of whether this worked** | An agent that did not design gzkit can rebuild what was decided and shipped from the records alone. No agent leads the judging of its own design. | *“okay, let's do that then”* | 2026-09-23 | Missing | **Talk first** |

## Remembering what was decided

| No. | Decision | What it says | The operator's words | When | In the specification | Next |
|---|---|---|---|---|---|---|
| 21 | **What you add to a handoff is direction** | Each addition stands, and an agent does not ask you to confirm it again. | *“yes, each entry adds, all stand, nothing is refused”*; *“On resume, read them as direction I've already given.”* | 2026-12-22 | The catalog's first outcome still says the opposite. Putting it right takes a new outcome, which only the operator admits | **Talk first** |
| 23 | **The campaign plan** | It says which abilities come next, toward a stated goal. One step is proving gzkit on someone else's project before 1.0. | *“a campaign focuses these abilities for specified goals”* | 2026-10-09 | No place for it | **Talk first** |

## Chores, issues, releases and users

| No. | Decision | What it says | The operator's words | When | In the specification | Next |
|---|---|---|---|---|---|---|
| 47 | **Which version a changed promise ships in** | You said a patch in September, and a minor release for a remodel in November. | *“should a mandatory patch release bump”*; *“we'd do a minor release”* | 2026-09-27 and 11-03 | Does not say | **Talk first** |

## Loose ends

| What | Why it matters | Next |
|---|---|---|
| The OBPI pipeline has not been compared with this specification control by control | Today's first reading found that the reviews of each task had been lost, and more may be missing. Other known differences come from the testing table of 2026-12-29 and from proofs that last until the requirement changes | Compare the whole inventory before the pipeline is built |
| Size limits for orders and tasks have no numbers yet | The OBPI's limits were measured on briefs. Task scoping *“does affect the efficacy of our tooling and our outcomes”* | Measure real orders and tasks, and bring the operator new numbers once there are enough |
| When may an outcome be withdrawn? The ruling of 2026-12-23 says after the package closes | Packages no longer have outcomes. It would now follow from the orders: once no open order works on it. That reading is the agent's | Confirm with the operator before it is built |
| `gzkit-web`, which makes gzkit.org, has no copy on GitHub | It is on one Mac | The operator says whether it may go there, private or public |
| The files that produce this specification have only a safety copy in Git | The scripts do not pass gzkit's own lint, so they cannot be kept as code yet | Rewrite them as proper code, or edit the pages by hand from then on |
| RO-0008's fixes, and the two new steps, are not committed | They are on one Mac, in the working tree and a local backup | The operator's own words send the order back to work |
| 1,269 recorded outputs that the ledger cites were not found, and 835 more are on one Mac (`DSC-0027`) | Nobody can look at that evidence again | Look on the other machines; then keep such output in Git |
| `docs/governance/record-contents.md` is not committed | This specification replaces it, and parts of it are wrong | Delete it when the operator agrees |
| Older pages still say some things this specification has changed: the requirements model, the charter's gate definitions, and the drydock contract on normal service | Two pages would disagree. The latest: all three say that every repair closes without Gate 5 in normal service, and the charter still ties the gates to ADRs and lanes. The contract still gives work packages outcomes: its general arrangement, its diagram, and lines 3054 and 3052. The drydock page asks only to show the operator a command, and not that they try it | Amend them when this is put in force |
| The code still runs the old way for most of what is ruled here (`DSC-0025`, `DSC-0026`) | Ruled is not built | An ordered list of what to build, once the last group is ruled |
| Nothing says what support a user can expect, such as which versions get fixes | It matters once somebody else uses gzkit (730 5.4.4) | Settle before the first outside project |
| Some files outside RP-0005's file list were committed under its trailer | The record of who changed what is off | Settle when RO-0008 is taken up |
| The old labels (drydock contract, line 3025) | Old rulings still carry them | Due with the move of all rulings to the ledger |
| Step 3 of the contract: four commands for packages and orders | On the way out of drydock | Built from this specification |
| Decisions 4 to 8 of the drydock contract | Each is the operator's, and none has been put | After this specification is in force |
| Closing an order on commits already landed needs Git 2.31 or newer | An older Git would fail | Say so in the external boundary for Git |

## Asked for, and not yet decided

Ideas the operator asked for in their own words. They wait in the pool.

| Idea | The operator's words |
|---|---|
| A message system | *“we lack a messaging/notification system, broadly, in gzkit”* |
| A way to choose from the pool | *“don't lose this.”* |
| A check on whether a skill still earns its place | *“see if a skill is still pulling its weight?”* |
| Handoffs that lead back to the transcripts | *“Handoffs need to refer to transcripts”* |
| Smaller, more focused agents | *“a series of much smaller, and much more focused agents”* |

## Closed

| No. | Decision | What it says | The operator's words | Decided | Went into | On |
|---|---|---|---|---|---|---|
| 30 | **Work stays inside its package's outcomes** | **Replaced.** Outcomes sit with the orders, and a package only groups orders. | *“B, a declared outcomes list at initiation”*; *“the outcomes sit with the orders and not the packages”* | 2026-11-22 and 2027-01-02 | [order](work.md#order-work-order-and-repair-order) and [work package](work.md#work-package-record) | 2027-01-02 |
| 25 | **How big one piece of work may be** | Two questions before the freeze: can one builder finish each task in one go, and can you judge the order in one sitting. The OBPI's measurements are kept and re-evaluated. | *“the agent could only handle one serious foray into the system”*; *“I'll agree with your recommendation for option A.”* | 2026-09-25 and 2027-01-02 | [how big a piece of work may be](moves-and-roles.md#how-big-a-piece-of-work-may-be) | 2027-01-02 |
| 14 | **A reviewer from another AI company** | The final reviewer of a work order is Codex. A fresh Claude stands in only when Codex cannot be reached. A repair may use either. | *“yes, absolutely yes”*; *“A”* | August 2026 and 2027-01-01 | [review](control.md#review) and [the work order pipeline](moves-and-roles.md#the-work-order-pipeline) | 2027-01-01 |
| | **The OBPI pipeline, adapted for work orders** | Every work order waits for you, at every level. It was not among the 52: you caught that it was missing. | *“we will adapt, as much as possible, the current gz-obpi-pipeline”*; *“that always required my attention - by design”* | 2026-11 and 2027-01-01 | [the work order pipeline](moves-and-roles.md#the-work-order-pipeline) | 2027-01-01 |
| 10 | **Work is complete when you have used it** | You try it before you approve it, where there is something to run, and what you saw is recorded. Where there is nothing to run, the page says why. | *“okay, A”* | 2026-12-16 and 2027-01-01 | [Gate 5](control.md#gate-5-decision) | 2027-01-01 |
| 2 | **The five gates** | They stay, as five questions every order answers. The talk the operator asked for took place. | *“do not abandon the five gates without a discussion with me”*; *“yes, keep all five gates as the five questions”* | 2026-09-22 and 2027-01-01 | [the five gates](moves-and-roles.md#the-five-gates) | 2027-01-01 |
| | **Group 6, words and limits** | Serious repairs need Gate 5, which narrows W79. The review limits stay, `accepted` becomes `ready`, history is kept for good, and ten loose ends. | *“approve group 6”* | 2027-01-01 | [normal service](moves-and-roles.md#normal-service), [order](work.md#order-work-order-and-repair-order) and [standing rules](standing-rules.md) | 2027-01-01 |
| | **What IEEE 730 offers** | It was evaluated, and five things were taken from it. | *“yes, approve all five”* | 2027-01-01 | [when work is checked](standing-rules.md#when-work-is-checked), [review](control.md#review), [Gate 5](control.md#gate-5-decision) and [order](work.md#order-work-order-and-repair-order) | 2027-01-01 |
| | **What was left of IEEE 1012** | Eleven additions, listed at https://gzkit.org/rulings/ieee-1012-what-is-left/. | *“yes, approve”* | 2027-01-01 | [review](control.md#review), [trial](control.md#trial), [receipt](control.md#receipt), [github issue](control.md#github-issue), [order](work.md#order-work-order-and-repair-order), [release package](release.md#release-package) and [when work is checked](standing-rules.md#when-work-is-checked) | 2027-01-01 |
| | **Checks made during the work** | It was open again. None during the build. Serious work is asked four questions before it and at the end, and one sweep runs between minor releases. | *“My intention is to run between minor releases.”* | 2027-01-01 | [when work is checked](standing-rules.md#when-work-is-checked) | 2027-01-01 |
| | **Risks are scored by how likely and how bad they are** | It was open again. A risk says how bad it would be, in one of the four words. How likely it is, is not stored. | *“A”* | 2027-01-01 | [risk](control.md#risk) | 2027-01-01 |
| | **Problems are graded by how severe they are** | It was open again. A GitHub issue carries one of the four words. How soon it is fixed is not stored. | *“i select A”* | 2027-01-01 | [github issue](control.md#github-issue) | 2027-01-01 |
| 1 | **Keep what worked, unless you retire it** | A working part of the old process carries over by itself. Dropping one takes your word. This was meant to guide everything that came after. | *“this is a loosening/renaming of the old systems, not abandonment or greenfield”* | 2026-10-30 | [keep what worked](what-it-stands-on.md#keep-what-worked) | 2027-01-01 |
| 3 | **Your command doctrine** | Seven lines of command and ten articles, which you ratified as gzkit's constitution. | *“ratify Part 0”*; *“I am in search of binding/bounding doctrine for gzkit to hold me and agents to account”* | 2026-10-08 to 10 | [the doctrine above this specification](what-it-stands-on.md#the-doctrine-above-this-specification) | 2027-01-01 |
| 4 | **Your duties, not only your powers** | You give input and attestation, and you follow doctrine until you change it. You are commander and captain, one person. | *“i am commander and shape intent, i am not crew, but i am captain, you are crew”*; *“i must also abide by and encourage doctrine and policy adherence”* | 2026-10-09 | [the operators duties](moves-and-roles.md#the-operators-duties) | 2027-01-01 |
| 5 | **gzkit's charter** | What gzkit is and its seven duties: catalog, work, repair, release, governance, assurance and continuity. | *“GZKit is the comprehensive realization of GovZero ALM”* | 2026-12-22 | [the charter](what-it-stands-on.md#the-charter) | 2027-01-01 |
| 6 | **Structure first, then migration** | Return to service is half the goal. The other half is moving the old work over, and then you decide what remains. | *“that's a two-part: structure/system and migration to it.”* | 2026-12-18 | [the goal is in two parts](what-it-stands-on.md#the-goal-is-in-two-parts) | 2027-01-01 |
| 8 | **A check that did not run never reads as passed** | Every check says passed, failed, not run, only advisory, or could not see. It was ruled to hold up the return to service. | *“This is very worrying”* | 2026-11-22 | [what a check may say](standing-rules.md#what-a-check-may-say) | 2027-01-01 |
| 9 | **No agent writes the evidence you judge** | `gz` pulls it from recorded results. An agent may explain it in plain words beside it. | *“this is bad”* | 2026-09-02 | [gate 5 decision](control.md#gate-5-decision) | 2027-01-01 |
| 11 | **Adding or removing a check is yours** | A new one first says what it protects, in your words, and what it will cost. Nothing gzkit already does is dropped in bulk. | *“I am unwilling to give up ANY of gzkit's behaviors”* | 2026-10-03 and 12-22 | [control list entry](control.md#control-list-entry) | 2027-01-01 |
| 12 | **What the agent you talk to may not do** | It may not change scope, steer or filter the inspector, send the surveillant, or return gzkit to service. | *“inspectors shouldn't decide other than for compliance”* | 2026-10-26 | [roles](moves-and-roles.md#roles) | 2027-01-01 |
| 13 | **Who runs the turn** | The agent carries out a turn, and the two of you plan it. Before a package's last check come five questions: what changed in the structure, what was reused, what got more complex, what is left undone on purpose, and what should make you reconsider. | *“claude runs the turn, we plan the turn.”* | 2026-12-17 | [how a turn runs](moves-and-roles.md#how-a-turn-runs) | 2027-01-01 |
| 15 | **A second opinion with the choices** | It comes beside the options, unedited, before you rule. | *“it is a 2nd opinion, not a usurped opinion”* | August 2026 | [ruling](control.md#ruling) | 2027-01-01 |
| 16 | **Changing agents' standing instructions** | Adding or removing one needs your word. Printing them again does not. | *“adding to cms entries would. removing items would.”* | August 2026 | [what is under control](standing-rules.md#what-is-under-control) | 2027-01-01 |
| 17 | **Every decision goes on the ledger, old ones too** | Other copies only show what the ledger holds. You overruled an agent that wanted to leave the old ones out, and ordered this built in the drydock. | *“yes, these should have been going to the ledger”*; *“this is so in the spirit of event sourcing”* | 2026-12-06 | [ruling](control.md#ruling) | 2027-01-01 |
| 18 | **A ruling names every place it applies** | One of your rulings missed a place, and a test kept blocking work for five weeks. | *“C with the Movement D amendment”* | 2026-09-24 | [ruling](control.md#ruling) | 2027-01-01 |
| 19 | **One glossary** | One list of words, with the rejected and retired ones, changed only through `gz`. | *“if we are serious about DDD, the this glossary is needed”* | 2026-12-06 | [glossary term](control.md#glossary-term) | 2027-01-01 |
| 20 | **Nothing is thrown away until its facts have a home** | That covers handoffs and recorded output alike. | *“i don't want purges until guaranteed summaries for action-taking remedies are in place”* | August and September 2026 | [how long things are kept](standing-rules.md#how-long-things-are-kept) | 2027-01-01 |
| 22 | **The product requirements document is approved** | It also names the next major version. | *“it should have never stayed in draft for that long”* | 2026-10-25 | [product requirements document](what-must-be-true.md#product-requirements-document) | 2027-01-01 |
| 24 | **The hunt for vibe-coded process** | A chore that looks for known signs, such as a check with no stated purpose, or work handed back to you as options. | *“vibe coded”*; *“an opportunity to vibe code instead of behave in discipline”* | 2026-10-25 | [chore](work.md#chore) | 2027-01-01 |
| 26 | **Limits on the integrity levels** | They sit beside the lite and heavy lanes and replace neither. Work that scores low never skips you. | *“Second axis, propose only”* | 2026-09-22 and 10-07 | [how hard to check](standing-rules.md#how-hard-to-check) | 2027-01-01 |
| 27 | **Parts built to be serviced** | Each part has its own tests, alarms and off switch. Each level of check has a standard list of what is switched off. | *“the parts we build are going to need their own mx awareness moving forward”* | 2026-11-03 | [parts are built to be serviced](what-it-stands-on.md#parts-are-built-to-be-serviced) | 2027-01-01 |
| 28 | **The repair side's own pipeline and crew** | A repair pipeline, four roles each built against its own way of failing, and a surveillant only you send. | *“yes, two pipelines on one runtime”* | 2026-11-03 | [two pipelines and several agents](moves-and-roles.md#two-pipelines-and-several-agents) | 2027-01-01 |
| 29 | **The rework limit follows the requirement** | Moving to a new order or package does not start the count again. | none on record: an agent’s wording, approved | 2026-10-31 | [stop](control.md#stop) | 2027-01-01 |
| 31 | **Try it first, then plan the tasks** | Make a rough attempt in a copy, see what breaks, undo it, then order the tasks. | none on record: an agent’s wording, approved | 2026-12-06 | [an order step by step](moves-and-roles.md#an-order-step-by-step) | 2027-01-01 |
| 32 | **Several agents at once** | Only when the work can be divided. Work on the same files goes one after another. | *“there is no point in spawing multiple workers if the work can't be subdivided”* | 2026-10-25 | [two pipelines and several agents](moves-and-roles.md#two-pipelines-and-several-agents) | 2027-01-01 |
| 33 | **When an outcome is verified** | Something a user meets needs a passing scenario and a unit test. Review findings are settled first. You confirm the requirements cover what was promised. | none on record: an agent’s wording, approved | 2026-10-18 and 12-16 | [what the other records do](moves-and-roles.md#what-the-other-records-do) | 2027-01-01 |
| 34 | **Three closing rules** | Ending an order leaves its outcome in place. An inspector's open findings hold the package. An order with something still switched off can only be paused. | *“Record explicitly that order termination leaves the outcome in place.”* | 2026-11-20 to 12-23 | [an order step by step](moves-and-roles.md#an-order-step-by-step) | 2027-01-01 |
| 35 | **The architecture is checked before work is frozen** | Your house style is one list, and only you add to it. | *“Read it: fund”* | 2026-11-08 | [architecture description](what-must-be-true.md#architecture-description) | 2027-01-01 |
| 36 | **Did the chosen model do the job?** | The record holds the model and how hard it was set to think, and the reviewer says whether it was up to it. | *“A (so model + effort)”* | 2026-10-05 and 10-10 | [dispatch](control.md#dispatch) | 2027-01-01 |
| 37 | **New roles and skills earn their place** | A role says what it keeps apart. None is dropped until a side by side trial shows it is not needed. | *“Fund.”* | 2026-10-27 | [position](control.md#position) | 2027-01-01 |
| 38 | **Say what a thing was for before removing it** | Code with no tests gets its requirements before it is reshaped. | none on record: an agent’s wording, approved | 2026-12-06 | [before something is removed](standing-rules.md#before-something-is-removed) | 2027-01-01 |
| 39 | **A check stops counting when its description stops being true** | It goes back to not accepted. | none on record: an agent’s wording, approved | 2026-10-31 | [control list entry](control.md#control-list-entry) | 2027-01-01 |
| 40 | **Chore runs go on the ledger, and chores seldom open issues** | A chore may find and fix. It opens an issue only now and then, after talking with you. | *“Runs yes, findings no”*; *“sparringly and in consultation with the operator”* | 2026-09-12 and 10-07 | [chore](work.md#chore) | 2027-01-01 |
| 41 | **What one GitHub issue is** | One cause, and everything it reaches. It is a failure to meet something you approved. It may also end as a duplicate, replaced, withdrawn or not to be fixed. | *“Two concepts (Recommended)”*; *“A: Declared intent of record”* | 2026-11-25 | [github issue](control.md#github-issue) | 2027-01-01 |
| 42 | **Where a fault came from** | So you can see whether gzkit's own fixes cause its faults. | *“Adopt, origin cites an id (Recommended)”* | 2026-10-03 | [github issue](control.md#github-issue) | 2027-01-01 |
| 43 | **Security is read from the files changed** | Not from a label somebody adds. | *“A: Read it from the diff”* | 2026-11-25 | [github issue](control.md#github-issue) | 2027-01-01 |
| 44 | **gzkit is built with a released gzkit** | A new rule governs the work only once it has shipped, and is proven on another project first. | *“build gzkit with gzkit, but with a released gzkit”* | 2026-10-10 | [gzkit is built with a released gzkit](what-it-stands-on.md#gzkit-is-built-with-a-released-gzkit) | 2027-01-01 |
| 45 | **gzkit says when it is time to release** | It weighs the finished work and recommends. You decide. | *“enough pipeline pressure to recommend a release”* | 2026-10-16 | [release package](release.md#release-package) | 2027-01-01 |
| 46 | **A release can carry a feature package** | Whole, or in parts. | *“sometimes I put prepared meals into the cart”* | 2026-10-30 | [release package](release.md#release-package) | 2027-01-01 |
| 48 | **gzkit's own files belong to gzkit** | An upgrade replaces them. A project's own records are never touched, and each project names its own attestor. | *“an adopter is not encouraged to modify anything about gzkit, it is not a good idea.”* | 2026-09-27 | [whose files are whose](what-it-stands-on.md#whose-files-are-whose) | 2027-01-01 |
| 49 | **Who is affected** | End users of a project that uses gzkit, and the checks themselves, count too. | *“all end users of an adopting system”* | 2026-10-26 | [architecture description](what-must-be-true.md#architecture-description) | 2027-01-01 |
| 50 | **Claude Code first, others later** | Get gzkit right there, then bring support to the rest. | *“we are better off just perfecting gzkit under Claude Code and THEN backporting support for others.”* | 2026-12-22 | [one agent tool first](what-it-stands-on.md#one-agent-tool-first) | 2027-01-01 |
| 51 | **Code-breaking tests only on settled code** | They are chores already. The limit to settled code was dropped. | *“I want canaries/mutants ONLY on stable codes with settled/mature contracts.”* | 2026-12-22 | [chore](work.md#chore) | 2027-01-01 |
| 52 | **A review of our rules for each new model** | Run as a chore when a new model arrives. | *“yes, they're my words”* | 2026-12-22 | [chore](work.md#chore) | 2027-01-01 |
