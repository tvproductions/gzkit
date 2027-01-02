<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# Moves and roles

**Status: in force since 2027-01-02, and every part is ruled.** Ruled does not mean built: each line says which. Who may act, in what order, and what refuses them. Each move has a purpose and a result that can be seen, as 24774 5.3 asks of a process; where order matters it is written, since a reader may not assume it (24774 5.3.4).

## Roles

| Role | Does | Never does |
|---|---|---|
| **Operator**, commander and captain | sets intent, admits outcomes, adds or removes a check, opens packages and orders, freezes requirements, chooses a repair's fix, approves revisions, accepts departures and risks, lifts any stop, decides Gate 5, attests releases | is never spoken for: their words are relayed, not written |
| **Coordinator** | the session the operator talks to: books the operator's moves, commences, dispatches, asks for an order to be marked ready | performs no work and signs no inspection; changes no scope, though it may propose a change; does not direct, override or filter the inspector; sends no surveillant; drops no hold without a recorded answer; does not return gzkit to service |
| **Craftsman, repair** | makes the change, one commit for each task | restores what they switched off |
| **Craftsman, restoration** | puts back what was switched off, and tests it | made the change |
| **Reviewer** | judges requirements before the freeze, and the work at the end; says whether the model used was up to it | did any part of the work |
| **Inspector** | checks each tag, and the whole record at the end; reports to the operator unedited | did any part of the work, or repairs what they find |
| **Surveillant** | watches from outside the work, and may ask for a stop on three things only: a safety issue, something built wrongly, or a broken critical requirement | acts unless the operator sends them |
| **Runtime, `gz`** | refuses a move whose conditions are not met, and writes the ledger | decides anything the operator must |

**Independence.** `gz` refuses a review by the agent named as the builder, and a tag cleared by the dispatch that hung it. **Ruled, not built** (operator, 2027-01-01): a reviewer or inspector must come from a different dispatch than the builder, which a name cannot dodge, and the record says how far apart they are: a different agent, a different model or a different vendor. The standards ask that the degree of independence be stated (15289 10.69, 10.72).

## The operator's duties

Ruled 2026-10-08 and 09 (*"i must also abide by and encourage doctrine and policy adherence. however, i can override and change policy too."*). The operator gives the input and the attestation that only they can give, is bound by the [doctrine](../GovZero/command-doctrine.md) until changing it on the record, and keeps the system's purpose whole.

## How a turn runs

*"claude runs the turn, we plan the turn."* (operator, 2026-12-17)

- **Only the operator ends a turn.** The agent records the finished move: where it began, what it aimed at, what changed, the evidence and how strong it is, and which decisions were whose.
- **Each question** is put so that the operator can explain what follows from it, challenge it, redirect it or stop it. A [second opinion](control.md#ruling) goes beside the choices, unedited, before the ruling.
- **Before a package's last check,** five questions are answered: what changed in the structure, what was reused, what new complexity was added, what is left undone on purpose, and what should make the operator reconsider.
- **A report says what ran, and at what strength.** A check that was skipped or only advisory is said to be so.

## Two pipelines, and several agents

**New work and repair each have a pipeline, on one runtime** (operator, 2026-11-03: *"yes, two pipelines on one runtime"*). The repair pipeline has a skill of its own. Neither is built for orders. The one for new work is [the OBPI pipeline, adapted](#the-work-order-pipeline). The pipeline is *"a very strong part of what gzkit did"*, and [what worked carries over](what-it-stands-on.md#keep-what-worked).

**More than one agent works at once only when the work divides** (operator, 2026-10-25: *"don't do multiples for the sake of it"*). Each has its own surfaces. Orders that overlap run one after another, and one session lands the work.

## The work order pipeline

**Ruled, not built.** *"we will adapt, as much as possible, the current gz-obpi-pipeline"*, and *"I'm saying that the WO IS the OBPI"* (operator, 2026-11). It *"always required my attention - by design"* (operator, 2027-01-01).

**The OBPI pipeline is replicated in full for work orders** (operator, 2027-01-01: *"we're going to fully replicate for work orders the OBPI pipeline. So that's given work."*). Its five stage procedures are the design, in `.gzkit/skills/gz-obpi-pipeline/`. This page is not a shorter replacement for them. Where it is silent or says less, the pipeline stands. It differs only where the operator has ruled a difference knowing what it changes. Before the build, every control in the pipeline's own inventory (`data/obpi_pipeline_control_inventory.json`) is marked as carried over, or changed by a named ruling.

- **Every work order needs the operator, at every [level](standing-rules.md#how-hard-to-check).** They open it, choose its approach, freeze it and decide it at Gate 5. No work order closes on a reviewer: that is for ordinary repairs only. The level changes how hard the work is checked, and never whether the operator sees it.
- **Between those points it runs by itself.** It goes from one stage to the next without stopping to report. It stops early only for a [stop](control.md#stop), such as a decision only the operator can make.
- **The five stages carry over:** load the context, build, verify, present the evidence, then sync and account. At the fourth it waits for the operator, always. It does not ask for their decision until an independent review has approved the work and its required findings are closed.
- **Each task is reviewed as it is built.** A fresh builder takes one task at a time. A requirements reviewer and a quality reviewer pass it before the next one starts, with two rounds of fixes at most. In the drydock one review at the end stands in for these.
- **How often tests run** follows the operator's testing table (2026-12-29), which wins where a skill asks for more.
- **The final independent reviewer is Codex** (operator, 2027-01-01), as in the OBPI pipeline. A fresh Claude stands in only when Codex cannot be reached, and the Gate 5 page says so. See [review](control.md#review).
- **It runs from its own skill and tools,** and never from a page of instructions (operator, 2027-01-02: *"we're not running the pipeline from the temporary agents, that requires the skill and tools."*). The build delivers all of it for work orders: the skill with its five stage procedures, the `gz` commands and records behind them, the hooks that hold the stages in order, and the builder and reviewers it sends. Until they exist no work order runs the pipeline, and no agent acts it out by hand.
- **The pipeline is not finished at Gate 5.** It is finished when the last stage has recorded the decision and synced the work.

## How big a piece of work may be

**Ruled, not built** (operator, 2027-01-02: *"on your question, I'll agree with your recommendation for option A."*). The reason is the operator's: *"the agent could only handle one serious foray into the system"* (2026-09-25). Past that it gets bogged down, *"into endless loops"*.

Two questions are asked before the freeze, and the first reviewer answers both:

1. **Each task:** can one fresh builder finish it in one go?
2. **The order:** can the operator judge the whole of it in one sitting at Gate 5?

`gz` shows the counts beside the answers, such as requirements, tasks and files. If either answer is no, the work is split, or the operator rules.

**The OBPI's measurements are kept, and re-evaluated.** *"the metrics on OBPI briefs and the limits on the pipeline is smart. So I'm not rejecting it. I'm just saying it needs to be reevaluated."* Its five limits came from 523 finished briefs (2026-10-13), and two of them count the length of a brief, which no longer exists. New numbers come from real orders and tasks: how big each was, beside how it went. The signs of trouble are rounds of rework, a builder that got stuck, and an order sent back.

**This is still a challenge, and not a settled matter.** *"task scoping remains a challenge that we have to get to grips with, because it does affect the efficacy of our tooling and our outcomes."*

## An order, step by step

| Move | Who | Purpose | Needs first | Leaves behind | Standing |
|---|---|---|---|---|---|
| **Open** | operator; in drydock the agent may open a repair order without asking for each | say a piece of work may begin | nothing above it; a package may list it then or later | the order, with its goal | ruled, built; the goal is not |
| **Review the requirements** | reviewer | find faults while they are cheap | the order's requirements | a review of each one; **and of the set as a whole** (29148 5.2.6) | ruled, built; the set is **ruled, not built** |
| **Choose the fix** | operator | decide how, before work (14764 6.2.1) | the cause, what else is touched, options with risks | `approved_fix` and their words | ruled; built, not committed |
| **Choose the approach** | operator | the same, for a work order | the ways it could be built, with the risk of each, or that only one was sensible | `approach` | **ruled, not built** |
| **Try it first** | coordinator | find the tasks and their sequence | a rough attempt in a throwaway copy, then undone | what broke, written into the `procedure`; tasks run from the smallest up | **ruled, not built** (2026-12-06) |
| **Freeze** | operator, by ruling (RM 353); the coordinator books it. Their words are recorded for a repair order, and refused for a work order | fix what will be judged | goal, scope, trials and stops; the review; for a repair, the chosen fix; every file placed on the [map of parts](what-must-be-true.md#architecture-description) | the baseline, the risk note and the sealed file list | ruled, built for a repair order; the four parts are **ruled, not built**, for both kinds |
| **Commence** | coordinator | start once it is safe | every surface switched off and inspected, or a stated reason for none | the order in work | ruled, built |
| **Build** | craftsman, repair | make each requirement true | a dispatch | commits, tasks, entries, proofs | ruled, built; one entry for each task is **not built** |
| **Restore** | craftsman, restoration | put back what was switched off | the work and its dispatch over | cleared tags, each inspected | ruled, built |
| **Run the trials** | any agent but the builder, or the operator | show it works where it must | the final code | a result for each trial in each place | **ruled, not built** |
| **Review the work** | reviewer | find what the builder missed | every requirement proved | a review, and findings | ruled, built |
| **Mark ready** | `gz`, asked by the coordinator; nobody can do it by hand | say it is ready to be decided | every requirement proved and reviewed; **every trial passed on the final code**; files inside scope; tags cleared or carried | readiness, booked | ruled, built; the trials are **not built** |
| **Inspect** | inspector | check the record is whole | the order is ready | a signature, or findings | ruled, built |
| **Gate 5** | operator | try it, then decide | the inspection, and the page shown | what they ran and saw, the decision, risks and words | ruled, built; trying it first is **not built** |

**Shorter ways.** An opened order may be closed at once: a *terminate*, or a *proceed* on work already landed, inspected for exactly those commits. An order ended by a stopping exit, `reopen` or `terminate`, is marked `ready` with its conditions unmet, and may then be closed but never with *proceed*.

**What goes stale, and when.** A proof grows old only when its requirement changes (operator, 2026-12-29). A trial must pass on the final code (operator, 2027-01-01), so a change to the code means they run again. A new version of something a trial ran on before Gate 5 does the same (operator, 2027-01-01). The final inspection is owed again when a tag moves or the order is sent back.

**Ending an order early.** It leaves the outcome in place. Withdrawing the outcome is a separate act of the operator's (2026-12-23), open to them once no open order is working on it (operator, 2027-01-02: *"A"*; not built). `gz` refuses while one is, and shows any work already finished for it, so that the operator can decide whether that stays or a new order takes it out. This replaces waiting for the package to close, since outcomes sit with orders. An order with something still switched off can only be *paused* (2026-11-20). An inspector's open findings hold the package's close, and not the order's (2026-12-03).

**Which release.** An order checks the state of its release (operator, 2026-11-27). `gz` shows the release that will carry it when it commences and again before Gate 5, and warns when no open one will. It does not stop the order (operator, 2027-01-01; not built).

**Going back.** *Continue* returns a `ready` order to work under the same freeze. A proof stands until its requirement changes (operator, 2026-12-29 and 2027-01-01), so only a changed requirement is proved again. The trials run again on the final code, a review is booked and a new final inspection is owed, since the earlier ones judged the work sent back. Built, and not yet committed or reviewed; as built it asks for every proof again. Three review rounds remain the limit; then a fresh agent sizes up what is left, once, and the operator rules. **Changing an order at work.** On the operator's words its goal, scope, trials or stops may change while it is being built. Its requirements stay fixed; a new one waits for a new order (operator, 2027-01-01). Not built.

**When a repair becomes a new feature.** The operator closes the repair order as *redirect*, naming the work order that takes over, so nothing done is lost (operator, 2027-01-01). Not built: today a redirect must name an order in the same package.

Nothing reopens a closed order: a later fault is a new GitHub issue.

## What the other records do

| Record | Move | Who | Needs |
|---|---|---|---|
| Product requirements document | approve an edition | operator | every need with a reason and a way to judge it |
| Outcome | admit | operator | a source |
| | specify | operator | its specification, with no open question |
| | verify | `gz` books it | every requirement proved; for something a user meets, both a passing scenario and a unit test; for a quality requirement, a proof for each thing it applies to; every review finding settled |
| | validate | worked out by `gz`, never booked | every requirement proved, and every order that delivered one proceeded. The proof need not be at the commit under review: it is current until its requirement changes (operator, 2027-01-01) |
| | release | the release record | it was carried by the release that shipped |
| | reopen | operator | the requirements to unlock, and why; it returns to `designing` |
| | block, defer | operator | a reason, and when it is looked at again |
| | withdraw | operator | their words; no open order working on it; never after release |
| Requirement, fix | edit | the coordinator makes it; a reviewer approves it | not yet bound; wording only, with the reason. A new meaning is a new requirement, and the operator's |
| | supersede | operator's order, by a new one | the requirement it replaces |
| Architecture decision | approve an edition | operator, apart from any other approval | the edition named, and its text pinned by its hash |
| | retire | operator | the reason, and what replaces it |
| The [feature package](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | leave draft | `gz`, by itself | every outcome admitted |
| | close | operator | its value, seen against its measure |
| Package | open, close | operator | to close: every order closed, the account of each, and no open finding of an inspector's |
| | add, move or remove an order | operator | the order in no other package; the ledger records where it went and why. An order may move half done (operator, 2027-01-01) |
| Revision | approve | operator; coordinator for pen and ink | the reason and the impact; refused ones are kept too |
| GitHub issue | classify | coordinator; the operator may correct it | enough to repeat it, or a note that it cannot be |
| | close | follows from its fixes | every fix holding |
| Stop | raise | anyone in the work | a trigger |
| | answer | the one the trigger names, or the operator | evidence |
| Risk | raise | anyone in the work | what could go wrong, and where it was found |
| | answer | whoever adds the control, decision or requirement; it is written on the risk alone | the id of what answers it |
| | accept | operator, at Gate 5 | the effect, in plain words |
| Departure | accept | operator | the effect, in plain words |
| Check, hook or guard | add, remove | operator | what it protects, in their words, and what it will wrongly refuse |
| Chore | set up | operator, once | what it checks, how often, and how far it may go |
| | run | anyone; on its schedule | nothing; it opens no order |
| Control list entry | accept | inspector; operator when its setting is below its role's default | a passed self-test, and the control seen to refuse |
| Return to service | return | operator | what the contract's exit lists, every tag cleared, the handback approved. A package whose remaining lines are all due later stays open to hold them |
| Campaign plan | approve an edition | operator | one goal; each waypoint and condition with a way to read it; the account of the edition before |
| Release package | change contents | operator | the release still open |
| | close | operator | the full suite passed, and seen by the operator: the known problems, the shortfalls accepted and the risks nothing answers |
| Retirement | announce, retire | operator | a replacement or *none*, what becomes of its old records, the risks it was guarding against, and users told in an earlier release than the one that removes it |

## The five gates

**Ruled, not built** (operator, 2027-01-01: *"yes, keep all five gates as the five questions"*; and 2026-09-22, to keep the five-gate vocabulary). Every order answers five questions. They add no step: each gate points to evidence the order already has.

| Gate | The question | The evidence |
|---|---|---|
| **1. Intent** | Did we agree what and why before starting? | the order's goal, scope and requirements, reviewed and frozen |
| **2. Tests** | Does the code do it? | a [proof](control.md#proof) for each requirement |
| **3. Documentation** | Does the manual say what it does? | the closing [review](control.md#review) checks the manual |
| **4. Behavior** | Does it work the way a user meets it? | the order's [trials](control.md#trial), and a scenario for what a user meets |
| **5. Decision** | Does the operator accept it? | [Gate 5](control.md#gate-5-decision) |

- **Every order answers all five,** in both lanes. A small one answers briefly: *no change to the manual* is an answer. An empty answer is not.
- **The Gate 5 page shows the answers to the first four,** each with what its evidence showed, and never only that a command ran (F-019, 2026-09-22).
- **The operator tries it before approving it,** where there is something to run (operator, 2027-01-01; see [Gate 5](control.md#gate-5-decision)).
- **The lane no longer picks the gates.** It says whether something others rely on changes.
- **A repair that closes on a reviewer** has the reviewer's confirmation as its fifth answer. See [normal service](#normal-service).
- **The old gate commands** go when the OBPI does. They attach to an ADR.

## Normal service

The testing table holds in the drydock and out of it. So do these (operator, 2027-01-01: *"approve group 6"*; not built):

- **Every work order comes to the operator,** whatever its level. See [the work order pipeline](#the-work-order-pipeline).
- **Serious repairs come to the operator too.** A repair order at critical or catastrophic needs Gate 5. One at negligible or marginal closes on an independent reviewer's confirmation, as ruled on 2026-12-06 (W79), before there were levels.
- **One review before the work, one at the end, and three rounds at most.** A work order also has [its pipeline's reviews of each task](#the-work-order-pipeline). Then a fresh agent sizes up what is left, once, and the operator rules.
- **A finding blocks** if it can happen in normal use, or if it could do [critical or catastrophic](standing-rules.md#how-hard-to-check) harm. Every other finding goes to the operator in one list.
