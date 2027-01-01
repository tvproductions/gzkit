<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# Moves and roles

**Status: DRAFT, 2027-01-01. Nothing marked *proposed* is ruled.** Who may act, in what order, and what refuses them. Each move has a purpose and a result that can be seen, as 24774 5.3 asks of a process; where order matters it is written, since a reader may not assume it (24774 5.3.4).

## Roles

| Role | Does | Never does |
|---|---|---|
| **Operator** | admits outcomes, opens packages and orders, freezes requirements, chooses a repair's fix, approves revisions, accepts departures and risks, lifts any stop, decides Gate 5, attests releases | is never spoken for: their words are relayed, not written |
| **Coordinator** | the session the operator talks to: books the operator's moves, commences, dispatches, asks for acceptance | performs no work, and signs no inspection |
| **Craftsman, repair** | makes the change, one commit for each task | restores what they switched off |
| **Craftsman, restoration** | puts back what was switched off, and tests it | made the change |
| **Reviewer** | judges requirements before the freeze, and the work at the end | did any part of the work |
| **Inspector** | checks each tag, and the whole record at the end; reports to the operator unedited | did any part of the work, or repairs what they find |
| **Surveillant** | watches, and may ask for a stop | acts unless the operator sends them |
| **Runtime, `gz`** | refuses a move whose conditions are not met, and writes the ledger | decides anything the operator must |

**Independence.** `gz` refuses a review by the agent named as the builder, and a tag cleared by the dispatch that hung it. **Ruled, not built** (operator, 2027-01-01): a reviewer or inspector must come from a different dispatch than the builder, which a name cannot dodge, and the record says how far apart they are: a different agent, a different model or a different vendor. The standards ask that the degree of independence be stated (15289 10.69, 10.72).

## An order, step by step

| Move | Who | Purpose | Needs first | Leaves behind | Standing |
|---|---|---|---|---|---|
| **Open** | operator; in drydock the agent may open a repair order without asking for each | say a piece of work may begin | nothing above it; a package may list it then or later | the order, with its goal | ruled, built; the goal is not |
| **Review the requirements** | reviewer | find faults while they are cheap | the order's requirements | a review of each one; **and of the set as a whole** (29148 5.2.6) | ruled, built; the set is **ruled, not built** |
| **Choose the fix** | operator | decide how, before work (14764 6.2.1) | the cause, what else is touched, options with risks | `approved_fix` and their words | ruled; built, not committed |
| **Choose the approach** | operator | the same, for a work order | the ways it could be built, with the risk of each, or that only one was sensible | `approach` | **ruled, not built** |
| **Freeze** | operator, by ruling (RM 353); the coordinator books it. Their words are recorded for a repair order, and refused for a work order | fix what will be judged | goal, scope, trials and stops; the review; for a repair, the chosen fix | the baseline, the risk note and the sealed file list | ruled, built for a repair order; the four parts are **ruled, not built**, for both kinds |
| **Commence** | coordinator | start once it is safe | every surface switched off and inspected, or a stated reason for none | the order in work | ruled, built |
| **Build** | craftsman, repair | make each requirement true | a dispatch | commits, tasks, entries, proofs | ruled, built; one entry for each task is **not built** |
| **Restore** | craftsman, restoration | put back what was switched off | the work and its dispatch over | cleared tags, each inspected | ruled, built |
| **Run the trials** | any agent but the builder, or the operator | show it works where it must | the final code | a result for each trial in each place | **ruled, not built** |
| **Review the work** | reviewer | find what the builder missed | every requirement proved | a review, and findings | ruled, built |
| **Accept** | `gz`, asked by the coordinator *(proposed)* | say it is ready to be decided | every requirement proved and reviewed; **every trial passed on the final code**; files inside scope; tags cleared or carried | readiness, booked | ruled, built; the trials are **not built** |
| **Inspect** | inspector | check the record is whole | acceptance | a signature, or findings | ruled, built |
| **Gate 5** | operator | decide | the inspection, and the page shown | the decision, risks and words | ruled, built |

**Shorter ways.** An opened order may be closed at once: a *terminate*, or a *proceed* on work already landed, inspected for exactly those commits. An order ended by a stopping exit, `reopen` or `terminate`, is accepted without being ready, and may then be closed but never with *proceed*.

**What goes stale, and when.** A proof grows old only when its requirement changes (operator, 2026-12-29). A trial must pass on the final code (operator, 2027-01-01), so a change to the code means they run again. A new version of something a trial ran on before Gate 5 does the same (operator, 2027-01-01). The final inspection is owed again when a tag moves or the order is sent back.

**Which release.** An order checks the state of its release (operator, 2026-11-27). `gz` shows the release that will carry it when it commences and again before Gate 5, and warns when no open one will. It does not stop the order (operator, 2027-01-01; not built).

**Going back.** *Continue* returns an accepted order to work under the same freeze. A proof stands until its requirement changes (operator, 2026-12-29 and 2027-01-01), so only a changed requirement is proved again. The trials run again on the final code, a review is booked and a new final inspection is owed, since the earlier ones judged the work sent back. Built, and not yet committed or reviewed; as built it asks for every proof again. Three review rounds remain the limit; then a fresh agent sizes up what is left, once, and the operator rules. **Changing an order at work.** On the operator's words its goal, scope, trials or stops may change while it is being built. Its requirements stay fixed; a new one waits for a new order (operator, 2027-01-01). Not built.

**When a repair becomes a new feature.** The operator closes the repair order as *redirect*, naming the work order that takes over, so nothing done is lost (operator, 2027-01-01). Not built: today a redirect must name an order in the same package.

Nothing reopens a closed order: a later fault is a new GitHub issue.

## What the other records do

| Record | Move | Who | Needs |
|---|---|---|---|
| Product requirements document | approve an edition | operator | every need with a reason and a way to judge it |
| Outcome | admit | operator | a source |
| | specify | operator | its specification, with no open question |
| | verify | `gz` books it | every requirement proved |
| | validate | worked out by `gz`, never booked | every requirement proved, and every order that delivered one proceeded. The proof need not be at the commit under review: it is current until its requirement changes (operator, 2027-01-01) |
| | release | the release record | it was carried by the release that shipped |
| | reopen | operator | the requirements to unlock, and why; it returns to `designing` |
| | block, defer | operator | a reason, and when it is looked at again |
| | withdraw | operator | their words; never after release |
| Requirement, fix | edit | the coordinator makes it; a reviewer approves it | not yet bound; wording only, with the reason. A new meaning is a new requirement, and the operator's |
| | supersede | operator's order, by a new one | the requirement it replaces |
| Architecture decision | approve an edition | operator, apart from any other approval | the edition named, and its text pinned by its hash |
| | retire | operator | the reason, and what replaces it |
| The [feature package](../ieee/requirements-model.md#13-the-taxonomy-the-one-home) | leave draft | `gz` *(proposed)* | every outcome admitted |
| | close | operator | its value, seen against its measure |
| Package | open, close | operator | to close: every order closed, and the account of each |
| | add, move or remove an order | operator | the order in no other package; the ledger records where it went and why. An order may move half done (operator, 2027-01-01) |
| Revision | approve | operator; coordinator for pen and ink | the reason and the impact; refused ones are kept too |
| GitHub issue | classify | coordinator; the operator may correct it | enough to repeat it, or a note that it cannot be |
| | close | follows from its fixes | every fix holding |
| Stop | raise | anyone in the work | a trigger |
| | answer | the one the trigger names, or the operator | evidence |
| Risk | raise | anyone in the work | what could go wrong, and where it was found |
| | answer | whoever adds the control, decision or requirement *(proposed)* | the id of what answers it |
| | accept | operator, at Gate 5 | the effect, in plain words |
| Departure | accept | operator | the effect, in plain words |
| Chore | set up | operator, once | what it checks, how often, and how far it may go |
| | run | anyone; on its schedule | nothing; it opens no order |
| Control list entry | accept | inspector; operator when its setting is below its role's default | a passed self-test, and the control seen to refuse |
| Return to service | return | operator | what the contract's exit lists, every tag cleared, the handback approved. A package whose remaining lines are all due later stays open to hold them |
| Release package | change contents | operator | the release still open |
| | close | operator | the full suite passed, and seen by the operator: the known problems, the shortfalls accepted and the risks nothing answers |
| Retirement | announce, retire | operator | a replacement or *none*, what becomes of its old records, the risks it was guarding against, and users told in an earlier release than the one that removes it |

## Normal service

Out of drydock, a repair order closes on an independent reviewer's confirmation and Gate 5 is not used (W79). The testing table holds in both. **Not yet ruled:** whether the three-round limit, the single end review, and what counts as blocking carry over, since they live on the drydock page.
