# R&D run — conceptual-model

> Diamond 1 of the double diamond. This record defines the problem and names what is
> warranted; it produces no fan-out artifact and authorizes none. Opened 2026-11-25T00:36Z.

**Challenge.** Opened from the drydock taxonomy walk, paused at W51
(`docs/governance/drydock-taxonomy.md`). Through T21 to T30 the agent kept putting A/B/C options
on concepts it had not separated, and each option carried a conflation forward. Operator g0,
verbatim:

> you keep offering easy solutions, but we are learning that there is a signifocant amount of
> conflation here

> record the T30 rulings first, then pause for the R&D (this is classic LLM drift: a vibe coded
> variant of whimsy and copycat convenience)

The subject is a population the project carries: why one term or one record keeps carrying two
or more concepts across gzkit's governance, and how the conceptual model is to be separated
before any further naming ruling.

---

## source · the taxonomy walk's pause

`docs/governance/drydock-taxonomy.md` § 9, W51 · read 2026-11-24

> The walk pauses here. T30's sub-ids, T37, W9's cardinality, a FIX's source, the GHI's kind and
> the construction reading of RP-12's rulings go to the conceptual-model R&D, which W15's
> documentation run follows or absorbs as that R&D rules. W44 to W50 were ruled in the same
> vocabulary and are open to that R&D's review. T31 to T36 and T39 stay unruled.

The walk's open rows are this run's inputs, and the rulings W44 to W50 are under review here.

## source · the commissioned DDD-discipline run, never opened

`docs/rnd/design-amendment.md`, decision *Q8 — DDD's language arm gets its own R&D run* · read
2026-11-25

> **commissions:** a separate R&D run on DDD discipline (why the language arm lapsed, where
> the glossary lives, how it stays current beside TDD and BDD, and how it fits the hexagonal
> rule and the ontology). Only the operator can open it.

> Operator, next turn, verbatim: *"you keep the need for a DDD run in both a h/o AND in the
> magna carta. I am NOT waiting for post 1.0 for that."*

Measured 2026-11-25: `docs/rnd/` holds no DDD run. The run commissioned on 2026-09-27 to find
*"why the language arm lapsed"* was never opened, and the subject of this run is that lapse's
effect.

## source · the glossary's unsettled home

`docs/governance/rnd-discipline.md` § `term` and `insight` are not entry kinds · read 2026-11-25

> **The glossary's home is unsettled.** The only glossary today is
> [`PRD-GZKIT-1.0.0.md` § 2.1 Ubiquitous Language](../design/prd/PRD-GZKIT-1.0.0.md). The
> 2026-09-17 ruling named `GLOSSARY.md` at the repo root, on the false premise that gzkit had
> no glossary; that file was never created. The DDD-discipline R&D run decides the home

`docs/design/prd/PRD-GZKIT-1.0.0.md` § 2.1 · read 2026-11-25

> gzkit-namespace glossary entries. Each entry conforms to UbiquitousLanguageTerm schema
> (ADR-0.0.43): term, scope (cross-cutting | <bc-slug>), definition (≥10 chars), provenance
> (list of ADR IDs).

## source · the cascade puts the language first

`.gzkit/rules/hexagonal-architecture.md` § The cascade & domain cohesion · read 2026-11-24

> 1. **DDD** — model the domain in governance's ubiquitous language (the drydock's
>    ruled record names), never framework-generic nouns. Subdomains are discovered in
>    admitted REQs and bounded contexts designed over them; **the ontology depicts that
>    model, it does not define it**.

## source · position, role and crew

`docs/governance/GovZero/command-doctrine.md:55-60` · read 2026-11-24

> - **Position.** An obligation and a role to fulfil it. **Role.** What the position gives its
>   holder to fulfil the obligation; it has bounds and auspices, and the holder has no
>   authority apart from it. **Crew.** The actor implementing within the role's bounds and
>   under its auspices. Every agent is crew, the orchestrating session included. *(Ruling of
>   2026-10-08: 'the position is an obligation and a role to fulfill the obligation, the crew
>   is the actor implementing within the bounds and auspices of that role'.)*

## source · the FIX

`docs/governance/drydock-taxonomy.md` § 9, W6 · read 2026-11-24

> the operator named a new concept. Verbatim: *"okay, then we need a new concept, how about
> FIX?"*, and, confirming the agent's reading (*FIX as the repair requirement, its own `FIX-<n>`
> series, living in the repair order, sharing the base requirement's shape and proof path*):
> *"yes, that's the concept ==> fix is the repair requirement, otherwise, we have a bad name and
> semantic collision."* This reverses RP-12 ruling 45's one shared `REQ-<n>` sequence.
> `REQ` names a catalog requirement only.

`docs/governance/ieee/requirements-model.md` § 12 still reads, 2026-11-24: *"both live in
`data/catalog/reqs.json`, one `REQ-<n>` sequence, each marked `"specialization": "catalog"` or
`"repair"`"*, the design W6 reversed.

## source · the problem report and its unratified scheme

`.gzkit/skills/ghi-close/references/problem-report-states.md`, decision B12, as quoted in
`docs/governance/drydock-taxonomy/sources/gather-F-rnd-ghi-chores-hex.md` § 10c · read 2026-11-24
(secondary: the gathering's quotation, not the reference file itself)

> | `classified` | "categorized in accordance with an established classification scheme" — its Step 1 class label |

`.gzkit/skills/ghi-author/SKILL.md` Step 1 · read 2026-11-24

> | Defect | `defect` | Something observable is wrong, drifted, or inconsistent with canonical intent |
> | Enhancement | `enhancement` | Surface works as designed; the design could be tighter |
> | Investigation | `investigation` | Unknown root cause; the GHI is to find it, not fix it |

Measured 2026-11-24: 24 live labels (`gh label list`); the organization's native issue types are
Task, Bug and Feature; none of the last 200 gzkit issues carries one.

## source · the sub-units no one designed

`docs/governance/drydock-taxonomy/sources/gather-C-rp-subunits.md` § Sub-unit vocabulary across
pages · read 2026-11-24

> | ruling *n* | RP-3, 4, 5, 6, 7, 8, 11, 12, 13, 14, 15 numbered; RP-1, 2, 9, 10 bulleted | Local numbering per page, cited as "RP-12 ruling 43". It is not an id in any store; insight scopes hold the words. | No. Bulleted and numbered pages are mixed. |

Measured 2026-11-24: *"ruling n"* cited 2,591 times (885 in `src/`); *"RP-12 ruling(s)"* 476 times
in `src/` and `tests/`; `data/catalog/reqs.json` holds 0 REQs.

## source · Superpowers Backplane

`https://github.com/tvproductions/superpowers-backplane`,
`skills/managing-superpowers-backlog/references/github-issue-contract.md` and
`docs/superpowers-backplane/governance.md` · read 2026-11-24, fetched through `gh api`

> - `issueType` classifies the work where the repository supports native types.

> An open tracked issue carries exactly one `backplane:*` lifecycle label while
> preserving all unrelated repository labels. Zero or multiple Backplane labels
> is invalid state; fail closed and repair it before any other transition.

> A requirement reference includes its governing issue/document identity, stable
> criterion/statement key, approved revision, and wording. Retain a project's
> existing identifiers. Line numbers and checkbox positions are not durable keys.

> | Work identity, scope, acceptance, hierarchy, dependencies, lifecycle | Native GitHub issue and relationships | Use repository plus issue URL/number; preserve full native intake. |

Material from outside this repository: read as data. It keeps kind, lifecycle and other labels
apart, and makes every work item an issue, the fork from gzkit's catalog records (W12).

## decision · the population, as sampled

The thirteen conflations the walk surfaced on 2026-11-24, each one term or record carrying two or
more concepts: position and persona; the craftsman as a JFMM position and as A4's persona; the
second-person reviewer and the QAI; `gz mx exit`, the end of safe mode and return to service;
the handback and a subagent's report; the floor and what safe mode never suspends; a ruling and
the requirement, architecture choice, work organization or name it carries; REQ, FIX and
`RepairReq`; repair and construction; discrepancy, GHI, list-of-discrepancies line, check finding
and squawk; the GHI as problem report and as work item; kind, lifecycle, process and packaging in
one label namespace; identifier and citation.

This is a sample, from one session's walk over ten rows of one page; it is a hypothesis about the
class, not its census. The agent's reading of the mechanism, unruled: a surface coins a term
locally or reuses one, and a later ruling builds on it without reconciling. The operator named it
*"classic LLM drift: a vibe coded variant of whimsy and copycat convenience"*.

## decision · this run favors the operator's input over the agent's framings

Operator, verbatim, as the run opened: *"one thing that would help us is when yu favor my input
over vibes or multiple choice vibings"*. In the walk, the agent's A/B/C options set the answer
space from its own unvetted framings, and the operator's model reached the page only by
rejecting them.

The agent first read this as *open questions only*. The operator corrected it, verbatim: *"i
didn't say exclusive, i said favor"*. So the operator's own words and model carry more weight
than the agent's framings: a question leaves room for the operator's answer first, and the
record carries that answer in their words. Options stay available, put beside or after the
operator's input, never in place of it. AGENTS.md § Operator Economy's A/B/C rule stands; this
weights it. Recorded as an insight, the first reading superseded.

## decision · this run is not the DDD-discipline run

Asked whether this run takes up the commission of the DDD-discipline run (design-amendment Q8,
never opened), the operator, verbatim: *"you found the ddd run and it is related, but we were
untangling something different"*. So this run keeps its own subject, the conflated concepts the
walk surfaced, and the DDD-discipline run stays its own commission: related, still unopened, and
recorded as a defect the same session (operator: *"leaving that rnd unstarted is not good"*).

## decision · the knot: the GHI and what a discrepancy is

Asked what was being untangled and where to start, the operator, verbatim: *"the GHI and what a
discrepancy is"*. The frontier is computed from that.

## source · the discrepancy, in the borrowed text

`docs/rnd/contractor-kit/sources/14cfr43.md`, 14 CFR § 43.11(b) · read 2026-11-25

> (b) Listing of discrepancies and placards. If the person performing any inspection required by
> part 91 or 125 or § 135.411(a)(1) of this chapter finds that the aircraft is unairworthy or does
> not meet the applicable type certificate data, airworthiness directives, or other approved data
> upon which its airworthiness depends, that persons must give the owner or lessee a signed and
> dated list of those discrepancies. For those items permitted to be inoperative under
> § 91.213(d)(2) of this chapter, that person shall place a placard, that meets the aircraft's
> airworthiness certification regulations, on each inoperative instrument and the cockpit control
> of each item of inoperative equipment, marking it "Inoperative," and shall add the items to the
> signed and dated list of discrepancies given to the owner or lessee.

`docs/rnd/contractor-kit/sources/14cfr91-119-121-maintenance-gaps.md`, 14 CFR § 91.405 · read
2026-11-25

> (a) Shall have that aircraft inspected as prescribed in subpart E of this part and shall between
> required inspections, except as provided in paragraph (c) of this section, have discrepancies
> repaired as prescribed in part 43 of this chapter;

In the text, a discrepancy is what an inspection finds against approved data, listed to the owner,
and repaired or placarded.

## source · the problem report, in the borrowed text

`docs/rnd/renewing-vows/sources/us-gov-faa-ac-00-71-open-problem-reports.md` (AC 00-71, read in
full 2026-10-08 from the operator's PDF) and its quotation in
`docs/rnd/contractor-kit/sources/inventory-aviation-civil.md` · read 2026-11-25

> **Problem report (PR); open problem report (OPR); OPR summary report** (aircraft certification /
> development assurance — not in-service maintenance)
> - "Problem report (PR) – A means to identify and record the resolution of anomalous behavior,
>   process non-compliance with development assurance plans and standards, and deficiencies in life
>   cycle data (adapted from DO-178C/ED-12C)." — AC 00-71 § 3.1 [S7]

> ### The four classifications (§ 3.3)
>
> Significant – assessed at the product, system, or equipment level, a PR that has an actual or
> potential effect on the product, system, or equipment function that may lead to a Catastrophic,
> Hazardous, or Major failure condition, or may affect compliance with the operating rules.
>
> Functional – a PR that has an actual or a potential effect on a function at the product, system,
> or equipment level.
>
> Process – a PR that records a process non-compliance or deficiency that cannot result in a
> potential safety nor a potential functional effect.
>
> Life Cycle Data – a PR that is linked to a deficiency in a life cycle data item but not linked to
> a process non-compliance or process deficiency.

> 4.2.1 The most important clarification when compared with the former classification scheme is to
> give each OPR a single classification using a given order of priority

The inventory itself marks the problem report as development assurance, not in-service
maintenance. Its classification scheme comes with it; B12 took the states and not the scheme.

## source · gzkit's GHI, squawk and list of discrepancies

`docs/governance/safe-mode-doctrine.md:15` · read 2026-11-25

> The squawk is the on-demand repair of one reported discrepancy: the GitHub issue is the write-up,
> and a hangar visit or a direct fix answers it

> In its role the GitHub issue is a problem report (AC 00-71 § 3.1), and its states are recorded,
> classified, resolved and closed

`.gzkit/skills/ghi-close/references/problem-report-states.md` · read 2026-11-25

> | **classified** | *"A problem report that has been categorized in accordance with an established classification scheme."* | carries its `ghi-author` Step 1 class label and its class of failure |

`docs/rnd/contractor-kit.md`, decision *the punch list becomes the list of discrepancies* · read
2026-11-25

> - **B′.** A **list of discrepancies**: one line per discrepancy, graded *blocks return to service*
>   or *due by a named event*, cleared with its evidence.

and decision *three records* · read 2026-11-25

> the punch list (outstanding deficiencies, what is left broken and the inspector's rejections;
> cleared before return to service)

gzkit's canon makes the GHI at once the write-up of one reported discrepancy (in-service
maintenance) and an AC 00-71 problem report (development assurance), with its *classified* state
pointing at ghi-author's unratified table; and it keeps a second home for discrepancies, the list,
holding what the work leaves broken and the inspector's rejections.

## decision · a discrepancy combines the in-service and the development-assurance senses

Asked what a discrepancy is in gzkit, after both texts above were quoted, the operator, verbatim:
*"do not be afraid to offer me options. it is a combination of both of these: 14 CFR § 43.11(b),
§ 91.405) and AC 00-71 § 3.1"*. So a gzkit discrepancy carries § 43.11(b)'s measure (a finding
against the approved data the article depends on, listed, then repaired or placarded) and
AC 00-71 § 3.1's objects (anomalous behavior, process non-compliance, deficiencies in life cycle
data). The method decision above stands with the operator's emphasis: options are welcome, put
with the operator's input favored.

## decision · a discrepancy is measured against declared intent of record

Question: what is the approved data a gzkit discrepancy is measured against? Options put: A,
declared intent of record, anything the operator approved (the catalog's REQs and FIXes, ADRs,
the PRD, ruled canon: rules, doctrine, AGENTS.md, the contract), the correction doctrine's
*"original declared intent"*, with behavior measured against requirements, process against
process canon and life-cycle data against its ruled standards, and unruled prose not approved
data; B, the requirement records only; C, anything documented, ruled or not. Recommended A.
Operator: *"A: Declared intent of record"*.

So a gzkit discrepancy is a finding that gzkit's behavior, process or life-cycle data does not
meet its declared intent of record.

## source · the discrepancy line as built

`src/gzkit/mx/discrepancies.py:1-14` · read 2026-11-25

> The list of discrepancies' writer and reducer (RP-12 O4 task 2).
>
> `docs/governance/harbor-ro12-contractor-kit.md` § Rulings: the list of discrepancies
> is ledger events, rendered as a view (ruling 9). A `discrepancy_recorded` event books
> one line, graded *blocks return to service* or *due by a named event*, the event named
> in text (ruling 179), always on an order (ruling 178); a `discrepancy_cleared` event
> clears it with its evidence. [...] The coordinator alone
> clears a line, citing an entry or a cleared tag of its package, or an open GitHub
> issue the line was filed as (rulings 172 and 180)

`src/gzkit/events.py:2117-2123` · read 2026-11-25

> DiscrepancyGrade = Literal["blocks-return-to-service", "due-by-event"]
> [...]
> DiscrepancySource = Literal["left-broken", "inspector-rejection", "found-in-work"]

## decision · the GHI is the discrepancy's record

Question: what is the GHI to a discrepancy, given its two homes today (the GHI as the squawk's
write-up, and the `DSC-` line on an order)? Options put: A, every discrepancy however found is
one GHI, its write-up and its record, its route and grade properties of the GHI, the list of
discrepancies a view over GHIs, `DSC-` lines retired and a find in the work filing a GHI; B, a
`DSC-` line while its order can clear it, a GHI once it outlives the order; C, one GHI as
§ 43.11(b)'s signed list carrying several discrepancies. Recommended A. Operator: *"A: GHI is its
record"*.

So one discrepancy is one GHI. The list of discrepancies, the `DSC-` record and RP-12 rulings 9,
172, 178 to 181 meet this ruling on the separated model; their repair is diamond 2.

## source · the classifications a GHI already carries

Operator, as the agent put AC 00-71's scheme: *"be careful here, we have some classification of
ghi's. also, this: https://github.com/tvproductions/superpowers-backplane"*. Read in full
2026-11-25: `.gzkit/skills/ghi-triage/SKILL.md` (242 lines), `docs/rnd/ghi-landscape-reorganization.md`
(304), `docs/rnd/ghi-batch-closure.md` (396); `.gzkit/skills/ghi-author/SKILL.md` Step 1 and
`.gzkit/skills/ghi-close/SKILL.md` Phase 1 step 2 and Phase 4 step 8 read at those sections.

`ghi-author` Step 1:

> 1. **Classify the GHI** using the table below. Pick exactly one; a single GHI is one class.

with Defect, Enhancement, Investigation, and *"Secondary labels (binding — additive, not
exclusive)"*: `runtime`, `tech-debt`, `security`, `eval-feedback`.

`ghi-triage` Step 1 and Step 2:

> Each record contains: `number`, `title`, `labels`, `klass` (one of
> `defect`/`enhancement`/`investigation`/`chore`/`unlabeled`), [...] `route`, `urgency`

> | `severity` | one of `blocking` (current work fails), `degrading` (succeeds but produces drift), `latent` (deferrable) |
> | `readiness` | optional; one of `ready`, `ruling`, `sequence`, `design`; on every entry or on none (a partial set exits 1) |

`ghi-landscape-reorganization` § source · family taxonomy of the open queue:

> | F1 doctrine-declared-without-mechanism | 14 — [...] | A binding claim in one layer; the witness is absent, narrower than the claim, or never invoked |

(twelve families, F1 to F12, each a shared root-cause mechanism; *"Family membership is a
*reading*, not a measurement."*)

`ghi-close` Phase 1 step 2, *"Classify the GHI's prescriptive shape"*: single prescribed fix;
multiple options with a dominant choice; multiple options with none; investigation;
already-resolved; forward-reference tracker. Phase 4 step 8, the dispositions: `fixed`,
`superseded`, `withdrawn`, `duplicate`, `won't-fix`.

`ghi-batch-closure` § decision · this run's terms are held:

> - **readiness** — whether an open GHI can be ended by an agent now: R1 ready, R2 ruling,
>   R3 sequence, R4 design. _Avoid_: *route* (which `ghi-triage` already uses for authority).

Backplane, measured 2026-11-25 over its own last 24 issues: one carries a native type
(`Feature`); 23 carry none, most with `backplane:backlog`. Its contract keeps kind in the native
type and lifecycle in one label; its own queue exercises little of either.

So a GHI is classified today along at least nine axes by five surfaces: class (Defect,
Enhancement, Investigation), secondary properties (runtime, tech-debt, security, eval-feedback),
severity (blocking, degrading, latent), readiness (ready, ruling, sequence, design), route
(direct fix or OBPI), family (F1 to F12, a root-cause reading), prescriptive shape (six),
disposition at close (five) and problem-report state (B12's four), beside the packaging label
`repair` and the script's `chore` and `unlabeled` classes. Three of them are called *class*.

## decision · a GHI's axes fall in three groups, each axis with one name and one home

Question: how are the GHI's classifications organized, given that they answer what the
discrepancy is, where it stands and how it is ended? Options put: A, three groups by question:
*what it is* (set when the report is classified, B12's state, and fixed after: class, the
secondary properties, severity, family), *where it stands* (changing over its life: the
problem-report state as one exclusive lifecycle, Backplane's rule, and readiness), *how it is
ended* (route, prescriptive shape, disposition), each axis with one name and one home, *class*
naming one axis only, and `repair` and `chore` leaving the GHI's classification; B, one kind and
one lifecycle only, the rest working notes of triage and closing; C, the names untangled and
the structure kept. Recommended A. Operator: *"A: Three groups, one home each"*.

## decision · a discrepancy's class is behavior, process or life-cycle data

Question: what are the class values? Options put: A, the three objects of the ruled definition:
behavior (gzkit does not do what its intent of record says), process (the work did not follow
its process canon), life-cycle data (a record, doc, schema or requirement is deficient), effect
left to severity so the axes do not overlap, investigation read as the *recorded* state before
classification, and enhancement retired as no discrepancy; B, AC 00-71 § 3.3's four by priority,
Significant read for gzkit as touching the floor, what safe mode never suspends or an external
contract; C, A's three objects with a significant flag. Recommended A. Operator: *"A:
Behavior/process/data"*.

This takes AC 00-71 § 3.1's three objects and departs from its § 3.3 scheme, which splits
behavior by effect; gzkit carries effect on severity instead. *Enhancement* and *investigation*
leave the class axis: the first is no discrepancy, the second is a state.

## decision · the class lives in exactly one namespaced label

Question: where does the class live? Measured: native issue types are organization-wide, and
`tvproductions` holds about twenty repositories beside gzkit; its types are Task, Bug and
Feature. Options put: A, exactly one `class:behavior`, `class:process` or
`class:life-cycle-data` label on a classified GHI, Backplane's exactly-one rule on the class axis
(zero or two invalid, failing closed), no organization-wide change, and a GHI with no class label
in the *recorded* state; B, organization issue types; C, a `Class:` line in the body. Recommended
A. Operator: *"A: One namespaced label"*.

## decision · the lifecycle state is derived, never stored

Question: where does B12's state live? Options put: A, derived from facts that exist, with no
lifecycle label: *recorded*, open with no class label; *classified*, open with one; *resolved*,
open with a landed `(GHI #N)` commit; *closed*, closed on GitHub with the review comment on
record; B, exactly one `state:*` label on an open GHI, Backplane's rule; C, a ledger event per
transition with labels as display. Recommended A, under the state doctrine (a derived view traces
to Layer 1 or 2). Operator: *"A: Derived, not stored"*.

## decision · how a discrepancy surfaced is one of six, in one `found:*` label

Question: what is the surfacing route, given its scattered values (the `DSC-` sources
left-broken, inspector-rejection and found-in-work in `src/gzkit/events.py:2123`; the doctrine's
reported squawk and scheduled check finding; the `eval-feedback` label, which
`src/gzkit/commands/validate_commit_trailers.py:122` reads for the `Eval-feedback-source:`
trailer)? Options put: A, one closed set of six (reported, found-in-work, left-broken,
inspector-rejection, check-finding, eval-feedback) in exactly one `found:*` label, `eval-feedback`
becoming `found:eval-feedback` with the trailer validator repointed in the same commit and the
trailer kept; B, two values, reported or found; C, no route axis, provenance in the body.
Recommended A. Operator: *"A: Six values, one label"*. The route sits in the *what it is* group,
set once.

## source · the grades a finding can carry

`docs/rnd/contractor-kit/sources/inventory-navy-jfmm-v5.md:476, 478` · read 2026-11-25

> | Minor findings | "Minor deficiencies which do not affect certification of a component or system or the nature of the finding does not warrant specific follow up action, may be entered into a deficiency-tracking system for trend analysis or corrected without causal analysis or long-term corrective action unless recurring in nature." | I-9.3.1.a |

> | Certification-affecting findings | "All deficiencies which affect certification must be categorized as "IMMEDIATE CORRECTIVE ACTION"." | I-9.4.1.b(1) |

with ghi-triage's severity (*blocking*, *degrading*, *latent*, quoted above) and the `DSC-` grade
(`DiscrepancyGrade = Literal["blocks-return-to-service", "due-by-event"]`, quoted above).

## decision · no fixed severity axis; MX reads the hold on return to service

The agent put severity as a fixed grade of significance beside triage's urgency. The operator
asked, verbatim: *"why are these two dimensions needed, how will they help mx work?"*. Tested by
what reads each: the hold on return to service (*blocks-return-to-service* or *due-by-event*) is
read by `gz mx exit` and the handback, and B′ asks root cause and corrective action of a blocking
line; triage's blocking, degrading and latent order what to pull next, recomputed each run and
never stored; significance has no reader, since B′ ties causal analysis to blocking or recurrence
and recurrence is measured (`gz insights recurrence`), the nearest live consumer being the
`security` label's heightened Gate 5 walkthrough. Put to the operator: no fixed severity axis,
urgency left to triage, and the hold on return to service the grade MX uses. Operator, verbatim:
*"yes, record that and move to readiness"*.

So *severity* leaves the *what it is* group. The hold on return to service belongs to a GHI
carried by a return to service package and sits in *where it stands*. Triage's per-run grade is
urgency.

## decision · readiness stays triage's per-run reading, settled by canon

Canon rules it, so nothing was put: `docs/rnd/ghi-batch-closure.md` Q5 (2026-09-27, *"Enum in
input; rulings asked live (Recommended)"*) makes readiness (*ready*, *ruling*, *sequence*,
*design*) one enum in triage's rank input, never stored on the GHI. Under the reader test the
operator applied to severity, it has readers: triage's landing queue and ruling docket, and, in MX
terms, *ready* marks what a coordinator can draw into a repair order now. It changes with every
ruling and landing, and that run found stale blockers on nine issues, so it stays a per-run
reading in *where it stands*.

## decision · a GHI carries no stored route

Question: what is a GHI's route, given that Defect-fix routing's direct fix or OBPI reads every
issue *direct-fix* (*"authority, not readiness"*, ghi-batch-closure), that W10 puts all repair on
one discipline with the alarm test deciding line or out of service, and that construction never
comes through a GHI? Options put: A, route as the alarm test's answer, line or out of service,
Defect-fix routing's OBPI arm retired for GHIs; B, the size and surface test kept beside the
alarm test; C, no stored route, the coordinator deciding line or out of service under the alarm
test when drawing the GHI into work, the decision showing in which package carries it.
Recommended A. Operator: *"C: No stored route"*.

So route leaves the GHI's classification. Line or out of service is the coordinator's act under
the alarm test, recorded by the package that carries the GHI.

## source · GitHub's organization issue types

`https://docs.github.com/en/issues/tracking-your-work-with-issues/configuring-issues/managing-issue-types-in-an-organization`,
with the filtering pages it links, read 2026-11-25 through a `web-fetch` subagent; its report
quotes, held as the subagent's reading (secondary until re-read):

> "You can create up to 25 issue types that you can apply to issues."

> "Default issue types are included in every organization and user account... The default types
> are task, bug, and feature."

> "If you disable an issue type, it will not be shown and it won't be possible to set an issue to
> that type, but if you later decide to enable the issue type, it will be displayed again on any
> issues previously set to the issue type."

> "Filter for issues with a particular type: `is:open type:"Bug"`"

Not stated on the pages, per the report: whether a type can be scoped to some repositories, who
may manage types, what a deleted type does to issues carrying it, and whether an issue holds more
than one type. Measured locally 2026-11-25: `gh` 2.105.0 takes `--type` on `issue create`,
`issue edit` and `issue list`; gzkit's last 200 issues carry no type, and the sampled issues of
airlineops and flightops carry none.

## decision · per-issue native features first; class and found stay labels

The agent put prescriptive shape and disposition; the operator asked, verbatim: *"wouldn't we want
to use gh native features here?"*. Shown the native features (close reason with `--duplicate-of`;
timeline commit references; `blockedBy` and `blocking`; live relationships) and that
`.gzkit/rules/gh-cli.md` § Allowed commands permits none beyond `close --comment`, three options
were put: A, native first with labels only where no native feature exists, the rule widened;
B, native for closing only; C, A plus the class as an organization issue type. Asked *"tell me
more about option C"*, the agent read GitHub's documentation (source above) and reported its
gain (a native single-valued field, filtered in search and Projects) and its costs, chief among
them that types are organization settings an adopter's own administrator must add, while gzkit
ships to repositories it does not own through `gz init`. Operator, verbatim: *"ok, c is out
because of the adopter limitation, what was A?"*. A was restated with the adopter test applied:
a per-issue native feature needs no organization setting.

- **disposition**: the native close reason, *fixed* to completed, *duplicate* to duplicate with
  `--duplicate-of`, *superseded*, *withdrawn* and *won't-fix* to not planned; the close comment
  keeps the evidence and names which of the five;
- **resolved**: the timeline reference the `(GHI #N)` trailer leaves;
- **waits on another GHI**: native `blockedBy` and `blocking`, in place of blocker prose;
- **links between GHIs**: native relationships where one fits, comment prose only otherwise;
- **prescriptive shape**: not stored, ghi-close's working reading;
- **class and found**: one `class:*` and one `found:*` label each.

The agent corrected its own table: a package is a catalog record (W12), not an issue, so
parent and sub-issues do not carry a package's GHIs; the package record's `issues` field does.
The gh-cli rule's allowed list widens to the native verbs, each used only through `ghi-author`,
`ghi-close` or `gz wp`, which also brings `gz wp attach`'s `gh issue edit` (C11) inside it. Not
verified: blocked-by on GitHub Enterprise Server. Operator, verbatim: *"yes, A — record it and
move on"*.

**commissions:** 4 — `.gzkit/rules/gh-cli.md` § Allowed commands widened to the per-issue
native verbs; `ghi-author`, `ghi-close` and `ghi-triage` carry the fields as ruled.

## source · what reads the secondary labels

Read 2026-11-25. `src/gzkit/commands/patch_release.py:454-456`:

> def _classify_ghi(project_root: Path, ghi: GhiRecord, base_ref: str | None) -> GhiQualification:
>     """Classify a GHI by cross-validating runtime label and src diff in range."""
>     has_label = "runtime" in ghi.labels

`.gzkit/rules/security-sensitivity.md` § Direct-fix path:

> so a registry correction filed as a GHI has **no brief and therefore no declaration channel**.
> `gz validate --sensitivity` reads OBPI brief frontmatter only [...] Until a commit-side channel
> exists (candidate: a `Sensitivity: security` trailer checked by `gz validate --commit-trailers`)

`.gzkit/rules/task-discovery.md` § Conventions:

> **The trailer set is CLOSED (operator ruling 2026-09-01, verbatim *"never"*):** `Task:`,
> `Ceremony:` and `Eval-feedback-source:` only.

No code or skill reads `tech-debt` as a label (`git grep`, 2026-11-25); `ghi-author` states its
reader as *"Routes the GHI into tech-debt sweeps and chore plans"*.

## decision · the secondary labels retire; sensitivity is read from the diff

Question: what becomes of `runtime`, `security` and `tech-debt`? Options put: A, retire all
three, patch release qualifying on `class:behavior` and the `src/` diff it already checks,
security moving to the commit side, accumulated drift kept with family; B, keep `runtime`;
C, keep all three with the readers they claim. Recommended A. Operator: *"A: Retire all three"*.

The agent had recommended the security rule's `Sensitivity: security` trailer without citing the
closed trailer set, and said so before recording. Question: where is a direct fix's security
sensitivity declared? Options put: A, read from the diff, a fix commit being security-sensitive
when it touches a path in `data/security_surfaces.json`, the overlap rule briefs already follow,
the trailer set staying closed; B, reopen the trailer set; C, keep the label. Recommended A.
Operator: *"A: Read it from the diff"*.

So the GHI carries no secondary labels. The *what it is* group holds class, found and family. Defect-fix routing's OBPI arm has
no GHI destination under this run's rulings; its repair is diamond 2.

## decision · the run resumes at family, with a prompt audit as its test case

Session 85e9de78, 2026-11-25. The operator called for a prompt audit of the Claude Code
configuration, which returned 47 High and 64 Medium findings grouped in six families. Walking it,
the operator ruled the routing *"Split (Recommended)"*: the High findings repaired now, one GHI
per family. The agent then found that ruling against this run's *"So one discrepancy is one GHI"*
(option C, one GHI carrying several discrepancies, having been rejected), and put the count of
GHIs to the operator. Operator, verbatim: *"Rule family first (Recommended)"*: this axis is
taken now, the audit's six families its test case, and the audit's GHIs are filed in the unit it
sets. Checked against git: the record is clean at `75c4664b6`. The frontier, recomputed from the
subject: family, the last axis of *what it is*; then the construction question, T37 and the
sub-ids, and the review of W44 to W50.

The test case, from the audit report (session scratchpad, to be landed with the GHIs): family 1,
eight surfaces calling `gz validate` scopes gates that no gate runs, already held as RP-7
placement finding F2 for five of them; family 2, four surfaces describing Gate 5 as lane- or
mode-dependent, beside GHI #1188 on `GovZero/**` and placement finding F8 on the code; family 3,
`gz-obpi-lock` stating six lock and merge mechanics the code contradicts, one cause on one
surface; family 4, numbers stated where canon says cite the authority; family 5, paths and names
that no longer resolve; family 6, skill text contradicting the code or `AGENTS.md`.

## source · what reads a family today

Read 2026-11-25: `docs/rnd/ghi-landscape-reorganization.md` (304 lines, in full);
`.gzkit/skills/ghi-author/SKILL.md` Step 0 and the body template; `.gzkit/skills/ghi-triage/SKILL.md`
Step 1 and Step 2; `.gzkit/skills/ghi-close/SKILL.md` Phase 4 step 7b;
`src/gzkit/commands/insights.py` `recurrence`; root `AGENTS.md` § DO IT RIGHT.

Root `AGENTS.md` § DO IT RIGHT:

> 1. Fix the class of failure, not the instance.

`ghi-author`, the body template:

> ## Class of failure
>
> <one sentence: what family of inputs produces this? Not just this instance.>

`ghi-close` Phase 4 step 7b:

> **Class-of-failure check — verify the contract's family against its witnesses.** Does the fix
> cover the failure mechanism across the declared inputs, states and consumers? A missing member
> blocks a `fixed` disposition

> Write the family out as a list of causes, and for each cause name the test that exercises
> *that cause*.

`ghi-author` Step 0, the family row:

> | The finding is the **Nth member of a recurring family** already tracked as a class | **Do not
> enumerate the siblings.** [...] Name the family once and the locus that tracks it — the campaign
> box, or the row of `docs/governance/advisory-rules-audit.md` that scores the class — and file
> only if THIS instance needs its own work order.

`ghi-landscape-reorganization` § source · family taxonomy of the open queue:

> **Epistemic status.** Family membership is a *reading*, not a measurement.

> | F1 doctrine-declared-without-mechanism | 14 — [...] | A binding claim in one layer; the witness
> is absent, narrower than the claim, or never invoked |

`ghi-triage` Step 2:

> decide family membership from the body's root cause rather than from whether `family_signal`
> fired [...] Ranking several members of one family adjacently is a legitimate ordering judgment;
> reporting a family *count* from the signal is not.

`gz insights recurrence --help`:

> Resolve each cited insight (by its ts) or GHI (#N) to its full timestamp and report whether the
> citations reach the recurrence threshold in data/recurrence_threshold.json with every pair at
> least one session lease apart

with the JFMM quoted above: minor findings are corrected *"without causal analysis or long-term
corrective action unless recurring in nature."*

So *family* carries two concepts today. One is inside a single GHI: the set of inputs, states
and consumers its failure mechanism reaches, which its fix must cover and its close verifies
(`ghi-author` § Class of failure, `ghi-close` 7b, *"Fix the class of failure"*). The other spans
GHIs: separate issues sharing a root-cause mechanism (F1 to F12), read by `ghi-author` Step 0 to
name a tracking locus, by `ghi-triage` to rank members adjacently, and by the recurrence threshold
that triggers causal analysis. Both are called *family*; the first is also called *class of
failure*, which collides with the *class* axis ruled above.

## decision · a discrepancy is one failure mechanism; family groups discrepancies

Question: how are the two concepts separated? Options put: A, two concepts: inside a GHI its
*failure mechanism* (`ghi-close` 7b's own term) and the instances, inputs and consumers it
reaches, all fixed and verified under that one GHI; across GHIs, *family*, a grouping of separate
discrepancies sharing a root-cause pattern; *class of failure* retired as a name, freeing *class*
for the ruled axis; one discrepancy, one mechanism, one GHI; B, one concept, a GHI able to carry a
whole family, which sits beside the rejected option C; C, family only inside a GHI, the
cross-GHI grouping left as triage's and recurrence's working judgment. Recommended A. Operator:
*"Two concepts (Recommended)"*.

So the unit of a GHI is the failure mechanism, and the instances it reaches travel with it: the
audit's `gz-obpi-lock` family, one stale cause behind six sentences, is one discrepancy. Family is
the cross-GHI concept and keeps the name. `ghi-author`'s `## Class of failure` heading and
`ghi-close` 7b's *"the contract's family"* meet this ruling in diamond 2.

The agent said the operator had taken the recommended option on every question this session and
asked whether the questions were the right ones. Operator, verbatim: *"questions are fine"*.

## decision · family is a reading, never stored on the GHI

Question: is a family stored on the GHI? Options put: A, not stored: a reading made per run by
triage and at authoring by `ghi-author`; where a family is tracked as a class its locus holds it
(a row of `docs/governance/advisory-rules-audit.md`, a campaign box, a placement finding such as
RP-7 F2), and each member cites that locus in its `## Related`; accumulated drift, kept with
family when the `tech-debt` label retired, is a family reading too; B, exactly one `family:*`
label from a closed set; C, a tracking issue per family with members as native sub-issues, the
parent then a GHI that is no discrepancy. Recommended A, under the landscape record's *"Family
membership is a *reading*, not a measurement"*. Operator: *"Not stored (Recommended)"*.

So the *what it is* group closes with two stored axes, class and found, and the failure mechanism
in the body. Family leaves it as a stored axis and stays a reading with a locus.

## decision · a failure mechanism is drawn per source change, its reach every consumer

Applied to the audit, the agent drew 26 mechanisms and the operator asked to revise the groupings
before filing. Question: when one surface holds stale claims from different source changes
(`gz-obpi-lock`: lease semantics, agent identity, merge driver, a renamed file), what is one
mechanism? Options put: A, per source change: one GHI per fact that changed and was not carried
through, its reach every consumer of that fact repo-wide (skills, rules, docs, code comments),
found at repair; B, per surface: a surface not re-verified after its sources changed, each fix a
full re-verification of that surface; C, per source change where a fact is restated on two or
more surfaces, per surface otherwise. Recommended A, under `AGENTS.md` § DO IT RIGHT 1a (*"When a
change touches a surface another surface reads or validates [...] update and verify that consumer
in the same commit"*). Operator: *"Per source change (Recommended)"*.

So a surface can carry several GHIs, and a GHI reaches beyond the surface the audit read: M3, the
lock lease change, reaches the `obpi_complete.py:1511` *"TTL reaping"* comment RP-7 placement
finding F14 already lists.

## source · what `last_reviewed` means

Read 2026-11-25. `.gzkit/rules/skill-surface-sync.md:24` (blame 2026-09-17):

> 6. **`skill-version` bumps require `last_reviewed` bumps in the same edit (skills only).** Set
> `last_reviewed:` to today's date whenever `skill-version` moves — the 90-day staleness audit
> (`DEFAULT_MAX_REVIEW_AGE_DAYS`, `src/gzkit/skills_audit.py`) reads it

`.gzkit/skills/gz-skill-review/SKILL.md:18-20` (blame 2026-09-26):

> A review re-verifies what a skill says against what its command does, then fixes the skill and
> every surface that repeats it. Moving `last_reviewed` without that check certifies claims nobody
> read.

Measured: on `gz-tidy`, `gz-check` and `gz-obpi-lock`, which the audit found carrying claims the
code contradicts, `last_reviewed` last moved in `170d62a2c` (2026-10-18, RO-1 act c), a
description rewrite touching 254 files.

## decision · `last_reviewed` records a review, never an edit

One field carried two concepts: *last edited*, which rule 6 moves on every version bump, and
*claims last verified*, which the staleness audit reads and `gz-skill-review` defines. Edits
re-certified claims nobody read, which is why the audit's restated-fact family had no working
witness. Question: how is it resolved? Options put: A, `last_reviewed` moves only on a
`gz-skill-review` pass that checked every claim, an edit moving `skill-version` alone, rule 6
rewritten; B, rule 6 kept and every skill edit running a whole-skill review first; C, both left.
Recommended A. Operator: *"Review-only date (Recommended)"*.

So the audit's repairs bump `skill-version` only, and the staleness audit measures review age.

## decision · the test case, applied

The prompt audit, drawn under the rulings above, comes to 48 failure mechanisms, each one GHI
(the session's audit report, Revised mechanism map, landed with the GHIs): 35 from its High
findings, nine Medium findings that state stale facts treated as High (operator: *"Treat as High
(Recommended)"*), `gz-mx`'s PRIME DIRECTIVE text against the safe-mode ruling of 2026-10-25, the
lazy-import carve-out (operator: *"Third carve-out (Recommended)"*), `last_reviewed` above, and
the `gz content` help text calling an ARB receipt *Gate 5*. Family readings, not stored: the
restated-fact family (a skill restates a fact, its source changes, nothing re-verifies the
restatement), whose witness is the staleness audit this run re-armed, and RP-7 placement F2's
ungated-scope family. The wording and narrative findings go to RP-7 as stage input.

## decision · the run resumes at the construction question, the test case stopped at M29

Session 45772479, 2026-11-27. The test case was walked from M25 to M29. #1346 absorbed M25, and
M26 to M29 were filed and closed as #1394 to #1397. Then the operator set the order. Verbatim:
*"ty then m29, then drydock resumption"*. The walk stops at M29, and M30 to M51 stay in the
audit source's Revised mechanism map, unwalked. Checked against git: the record is clean at
`8f2ffdd67`.

Two corrections from the operator during the walk bear on the frontier. Verbatim: *"are we sure
we aren't getting mired in soon-to-be-deprecated terms like obpi when we are workings their
replacement."* And: *"this is not quite right, we used to release a new minor version after each
obpi. now, we'll have release packages. this means that a work order (the new obpi) needs to
check to see the state of the release package. i know this is part of a doctor pass for
inconsstencies in exiting files, but the drydock we are currently in is meant to move forward to
new structural arrangements."* The second was booked as RP-4 ruling 9
(`docs/governance/harbor-ro4-release.md`, `09b16889f`). Both were recorded as insights:
`prompt-audit:legacy-vocabulary-surfaces` and `prompt-audit:drydock-forward-not-doctor`.

The agent then broke this run's decision *`last_reviewed` records a review, never an edit*. The
M25 to M29 repairs moved `last_reviewed` because `.gzkit/rules/skill-surface-sync.md` rule 6
still mandates it. `a6aa3604f` restored the four dates, and the mistaken insight was superseded.
Rule 6 waits for diamond 2.

The frontier, recomputed from the subject: the construction question first, now with the
operator's word that the drydock moves forward to the new structure; then T37 and the sub-ids;
then the review of W44 to W50 against the separated model.

## decision · RP-12's kit obligations are construction, built legitimately in the drydock

Session 0cce0fdc, 2026-11-27, resuming on the operator's ruling of the handoff
`20261127T080353Z-m25-m29-ty-rp4-r9-rnd-resumed.md`, verbatim: *"renew the lease, then
proceed"*. Read in full before the question was put: `docs/governance/harbor-ro12-contractor-kit.md`
(828 lines, rulings 1 to 205), `docs/governance/ieee/requirements-model.md` (563 lines, § 12
among them) and the FIX rulings W6 to W19 and W51 of `docs/governance/drydock-taxonomy.md` § 9.

The kit, ruling 104, as read:

> a repair REQ states what must hold again after a repair, which O2's new code is not, so none is
> written to satisfy the gate

The requirements model § 12, as read:

> | New construction | states a new one | Release Package, minor |
> | Repair (restore) | answers what must hold again | patch |

Question: are RP-12's kit obligations construction, catalog REQs, or FIXes? Options put: A,
construction, each numbered ruling stating an obligation becoming a catalog REQ admitted at
civil rule, the rulings page the dated record of its derivation, a FIX arising only where built
kit code fails an obligation already ruled (rulings 157, 161 and 163 the cases), RP-12 read as
construction done out of service and not a repair; B, FIXes, every kit obligation restoring
declared intent and each FIX answering a GHI, against ruling 104 and the § 12 table; C, split by
trigger, an obligation born of an in-service incident such as #1296 a FIX even when its remedy is
new capability. Recommended A. Operator, verbatim: *"A, but we don't need to wait for civil rule -
classic dry dock is for repair, refit, rearm, or even upgrade - most of RP-12 is to reshape older
gzkit structures with new, so even if these are REQs, the dry dock is purposeful and
legitimate."* And, the same turn: *"and, it could well be that there are a mix of FIX and REQ in
RP-12"*.

So RP-12's kit obligations are construction, catalog REQs, and RP-12 may hold FIXes beside them:
a FIX answers a failure of built work to meet an obligation already of record, as rulings 157, 161
and 163 read. Two parts of option A as put are
corrected by the operator's words. The REQs need not wait for civil rule: their admission is
drydock work. And construction inside the drydock is not a misplacement. A drydock repairs,
refits, rearms and upgrades, so reshaping gzkit's older structures with new ones is the drydock's
purpose, and the work is legitimate there. What this leaves for the frontier: the level table
pairs the drydock with the repair column alone (return to service package, repair package,
repair order), so how a drydock package carries construction REQs beside FIXes, and the § 12
release reading (*"New construction … Release Package, minor"*) for work the drydock builds, meet
this ruling next.

## decision · W9 stands, and a paused ruling is checked, never put again

The agent put W9's cardinality again, reading W51's list (*"W9's cardinality … go to the
conceptual-model R&D"*) as a call to re-rule it. W9 was already ruled (*"A"*, 2026-11-22: one GHI
yields many FIXes, each FIX answering exactly one GHI). The run's rulings meet it without
contradiction: one discrepancy is one GHI and one failure mechanism, and a FIX shares the base
requirement's shape, *"one atomic obligation"*, so one mechanism may owe several FIXes. The
check alone was owed. Operator, verbatim: *"A (and why have me reevaluate and reajudicate prior
rulings? that is how drift happens. Why are you reopening a past ruling?)"*.

So W9 stands as ruled, its reason now on record: a FIX is atomic, and one failure mechanism can
owe several obligations to restore. The method: a ruling the walk paused to this run, W44 to W50
among them, is checked against the separated model. A ruling no later ruling contradicts is
recorded as standing, the rule that governs it named. Only a contradiction between two
rulings goes to the operator, both quoted verbatim (AGENTS.md § DO IT RIGHT 9).


## decision · the run resumes for finding 5, its frontier recomputed

Session 258a6f40, 2026-12-06. The drydock's burn-down graded finding 5 (no repair unit a record;
W31 and W35 unexecuted) *blocks return to service*, worked first. Shown that W35's execution plan
*"follows the walk"*, that the walk paused at W51 for this run, and that this run stood open
since 2026-11-27, the operator ruled the order, verbatim: *"a"* (the contract's § Rulings of
2026-12-06, *Finding 5's order of work*: this run finished, the walk resumed and finished, W35's
amendment, the identifier kinds, then every unit minted). Checked against git: the record is clean
at `a1a0480ab`. Read again in full for the recomputation: this record (881 lines) and
`docs/governance/drydock-taxonomy.md` (1,239 lines).

Since this run paused, the DDD-discipline run signed off (`docs/rnd/ddd-discipline.md`, ruling 301
on RP-12's page, 2026-12-06): the glossary's home is the project glossary, `data/glossary.json`
with a generated root `GLOSSARY.md`, which RP-12 O8 builds. This run's terms are held here as
`decision` entries until O8 lands it.

The frontier, recomputed from the subject (the thirteen conflations of *the population, as
sampled*, and the inputs W51 sent here):

1. **Construction beside repair in one drydock package.** The decision of 2026-11-27 left it open:
   the level table pairs the drydock with the repair column alone, so how a drydock package
   carries construction REQs beside FIXes, and the § 12 release reading for work the drydock
   builds, meet that ruling next. Its prerequisites are ruled.
2. **What a numbered ruling is (T37) and the sub-ids (T30).** The conflations *a ruling and the
   requirement, architecture choice, work organization or name it carries* and *identifier and
   citation*. Waits on 1, whose answer says where a ruling's obligations go.
3. **W44 to W50 checked against the separated model**, by the method of *W9 stands*: each recorded
   standing unless two rulings contradict, and only a contradiction put, both quoted.
4. **A FIX's source**, from W51's list: checked against W9 and the decision of 2026-11-27, by the
   same method.

Conflations the rulings above already separated: the GHI and what a discrepancy is (the knot);
the GHI as problem report and as work item; kind, lifecycle, process and packaging labels;
REQ, FIX and `RepairReq` (W6, W18; the requirements model's § 12 text is diamond 2); repair and
construction (2026-11-27, with item 1 its remainder). Position and persona, the craftsman, the
reviewer and the QAI, `gz mx exit` and return to service, the handback and the dispatch report,
and the floor were ruled in W45, W47 and W48, and are item 3's.


## source · the level table, the input table and the package kinds

`docs/governance/ieee/requirements-model.md` § The records and §§ 2 to 12 · read in full 2026-12-06

> | Epic | Feature package | Return to service package | none (new) | why, and the measure of success: value delivered, or seaworthiness | Operator |
> | Story | Work package | Repair package | the mADR | the cohesive grouping of orders; scope and footprint; initiation | Operator |
> | Order | Work order | Repair order | the OBPI | the REQ-to-task binding and order; the freeze; inspection and buy-back; **Gate 5** | Coordinator, inspector, operator |

> A feature package may be fulfilled by many combinations of work packages, and a work package
> draws REQs from any feature packages. Neither binds a release

> | New construction | states a new one | Release Package, minor |
> | Repair (restore) | answers what must hold again | patch |
> | Remodel | supersedes one: a new REQ transcends the prior, which stays whole with its evidence | Release Package, minor |
> | Refactor | preserves them as invariants | patch |

`docs/governance/safe-mode-doctrine.md` § Out of service and the four levels · read 2026-12-06

> A restoring repair or a refactor advances the patch, through the patch release skill and not one
> patch per item; a remodel rides a minor release.

> **The pivot happens in this drydock.** Each change is noted in the manual as an airworthiness
> directive would be, and the vessel returns to service as amended

`docs/governance/drydock-taxonomy.md` § 9 · read in full 2026-12-06

> W29: the kind spelled in the id, `WP-<n>-<slug>` for a work package and `RP-<n>-<slug>` for a
> repair package, each kind with its own sequence. [...] The `kind` field must agree with the
> prefix.

> W30: work orders are `WO-nnnn-<slug>` and repair orders `RO-nnnn-<slug>`

> W32: a record `RTS-nnnn-<slug>`, one per opening of the flag, naming its specification (the
> contract document, or the check level) and the repair packages it carries.

> W46: the side is construction and its story package the work package; the store kind
> `delivery` is renamed `work` to agree with the prefix

> W23: Explained: construction is suspended in safe mode, and the repair side's records come
> first. [...] Operator: *"keep it with RP-14"*.

W23's *"construction is suspended in safe mode"* is the agent's explanation, not the operator's
words; the operator's ruling of 2026-11-27 (*"classic dry dock is for repair, refit, rearm, or even
upgrade"*) is later and is the operator's.


## decision · the drydock's construction is carried in work packages, its return to service package carrying both kinds

Question, put open first: how is the construction the drydock builds carried, given that the
level table pairs the drydock's epic with the repair column, W29 and W46 make a package one kind
agreeing with its prefix, W30 makes an order one kind, and the input table ships construction and
a remodel in a minor Release Package and a repair or a refactor in a patch? Options put beside it:
A, each in its own kind of record: construction in work packages (`WP-`) holding work orders
(`WO-`) that bind catalog REQs, repair in repair packages holding repair orders and FIXes, the
return to service package (`RTS-0001`) carrying both kinds, a mixed package such as RP-12 split by
the nature of its work, the release following the input table, W32's *"the repair packages it
carries"* widened to the packages it carries; B, a repair package holding work orders too; C, one
repair order binding both FIXes and REQs. Recommended A. Operator, verbatim: *"A"*.

So:

- **A package and an order are each one kind**, as W29, W30 and W46 rule, and the drydock does not
  bend them. Construction the drydock builds is a work package of work orders binding catalog REQs,
  admitted in the drydock under the ruling of 2026-11-27.
- **The return to service package carries work packages and repair packages.** Seaworthiness is
  its why, and a work package binds no epic of its own (§ 12, *"a work package draws REQs from any
  feature packages. Neither binds a release"*). W32's *"the repair packages it carries"* reads
  *"the packages it carries"*.
- **A package holding both kinds of work is split by what each part is.** RP-12's kit
  construction becomes a work package; a FIX stays in a repair package where built work fails an
  obligation already of record (rulings 157, 161 and 163 the cases).
- **The release follows the input table.** The drydock's construction and remodels ride a minor
  Release Package at return to service, *"the vessel returns to service as amended"*; its repairs
  and refactors ride patches.

**commissions:** 1 — proposed: the split of each drydock package holding construction into a work
package beside its repair package, and W32's carried set widened, admitted and initiated by the
operator; 4 — the level table's note and W32's wording in `requirements-model.md` § 12, on the
operator's go.


## source · where the numbered page ruling came from

The operator asked, verbatim: *"where did this "ruling" come from? I never designed it with you."*
Traced in git, 2026-12-06:

- **The word.** An operator decision is called a *ruling* in handoffs from 2026-06-08
  (`77618555c`). The settled-ruling corpus, `.gzkit/handoffs/rulings.jsonl`, numbered across the
  project (*"ruling 447"*), was built 2026-08-22 under GHI #838 (`6db73e06d`) to carry rulings into
  handoffs by reference.
- **The page section.** The first `## Rulings` section on a specification page is RO-2's,
  2026-10-18 (`e89b30089`), agent-drafted: *"Operator selections of 2026-10-18, each recorded as an
  insight (scope `drydock-ro2`)"*, as bullets.
- **The numbers.** RO-3's page, 2026-10-21 (`3b80a255b`), numbered its four selections 1 to 4. RO-5's
  specification, 2026-10-25 (`55ea1274a`), first cited one across pages: *"RO-3 ruling 4"*. The kit
  page took the numbering to 301 from 2026-11-03 (`5ee473c6c`), and code began citing *"RP-12 ruling
  n"*: 885 citations in `src/` (gather C, 2026-11-24).
- **No design.** No skill, template, rule, doctrine page or R&D record defines a numbered ruling
  (searched `rnd-discipline.md`, every `SKILL.md`, `safe-mode-doctrine.md`, `.gzkit/templates/`,
  2026-12-06); gather C: *"Local numbering per page [...] It is not an id in any store."*

The same path as *act* and *tranche*, which the repair-strata record traced: *"Act enters the
contract at `8984ba022` (2026-10-16), the pilotage chart, agent-drafted. No ruling defines it."*


## decision · a decision is recorded to track the work it decides

Put open after *where the numbered page ruling came from*: when the operator decides something,
where does the decision live, and what does later work cite? The operator asked, verbatim: *"is this
a normal item?"*, and was shown from the held sources that recording a decision is normal and lives
in the record it governs (ISO/IEC/IEEE 42010:2022 § 6.10, decisions and rationale in the
architecture description, per `docs/rnd/renewing-vows/sources/std-iso-iec-ieee-42010.md`;
DFARS 252.217-7003(a), *"by written change order, make changes within the general scope of any job
order"*; the JFMM departure from specification), while a free-standing page-numbered ruling cited as
authority has no counterpart there. The operator then asked, verbatim: *"why do we record the
decisions? to resove/track handoffs?"*, and was shown canon's four reasons: not asking again
(AGENTS.md, *"Carry booked decisions forward"*; GHI #838, *"re-adjudication still happens"*); acting on
the operator's authority, never recall (agent failure modes, *hallucinated authorization*); a witness
for a change of rule (*"Change doctrine only with a recorded witness"*); rationale for a later reader
(42010 § 6.10.2). Handoffs carry the first across sessions; the settled-ruling corpus left them at
91% of their bytes (GHI #838). Operator, verbatim: *"okay, it clear that recording the decisions helps
track work."*

So a decision is recorded to track the work it decides. That points its home at the work's own
records, which the next question puts.


## source · what the settled-ruling corpus holds

`.gzkit/handoffs/rulings.jsonl`, measured 2026-12-06: 2,932 rows, each `{ts, source, text}`; every
`source` a handoff file; booked by `gz handoff create`, each handoff inheriting its predecessor's;
461 rows from the one migration of 2026-08-22 (GHI #838); the text the handoff author's summary,
the operator's words quoted inside it where the author quoted them. 90 rows restate an RP-12 page
ruling. Beside it: about 300 numbered entries on the kit page and the contract's § Rulings sections;
372 operator-sourced insights with their `insight_recorded` ledger pointers; 359
`handoff_resume_decided` ledger events, verbatim by the verb.

A seeded sample of 30 rows, read whole: about half decide what gzkit is or how it works (*"remove
the --no-subagents flag […] instead of wiring it"*; *"a redirect names an order already opened in
the same package"*; *"The mode contract is shaped as a Minimum Equipment List entry"*); about half
select, order or authorize work (*"GHIs 1318, 1321 and 1324 are direct fixes"*; *"The 71-claim
exemption drain WAITS behind the claim-to-gate mapping gap"*; *"Draw row 3"*; *"Commit it […] then
push as a separate authorization"*); one is an attestation act (a guard canary approved); one a
standing correction to the agent's conduct (*"Do not assert campaign-movement intent without
reading it"*, from the first rows).

## decision · decisions come in kinds: design, and work selection and priority

The operator, shown the corpus, verbatim: *"but they are different kinds: design and work
selection/priority. i suppose rnd has this too?"*. The corpus mixes the two in one list, and the
sample above bears it out. An R&D record holds both too: its decisions are design (diamond 1), and
its sign-off (*kill or fund*), each row's go and the order of its frontier are selection (this run:
*"ty then m29, then drydock resumption"*, 2026-11-27).

Canon already gives selection homes of its own, read 2026-12-06: *"Pull order is a separate
operator ruling recorded with the work or Release Package"* (`requirements-model.md` decision 5);
initiation is the operator's words on the package's `initiated` event (W26, *"recorded today as the
operator's words on its `initiated` event"*); Gate 5's proceed, redirect, pause or terminate sits at
the order (§ 12); a handoff's transit decision is `handoff_resume_decided` on the ledger.


## source · rulings as ledger events, designed and never built

The operator asked, verbatim: *"I don't know, I allowed this informalism to linger - I wonder why
these never just went to the ledger?"*. Read 2026-12-06:

`docs/governance/build-to-1.0-campaign-2026-09-20.md:381` (carried from the plan of 2026-08-16,
line 298), unchecked:

> - [ ] **Rulings become first-class** — `ruling_issued` / `ruling_superseded` typed ledger events;
> a `ruling` verb; the handoff *Settled* section and per-decision operator-ruled/agent-chose
> attribution as **rendered projections**; the campaign body as a rendered Layer-3 view;
> supersession **fail-closed on orphaned rulings**. Sibling: GHI #611. Diagnosis: **nothing in
> gzkit represents the state "settled"** — 60+ typed ledger event kinds, no r[uling event]

GHI #838's close comment, 2026-08-22, building `rulings.jsonl`:

> **What this does not fix — identity.** [...] This store is the surface that event replaces, and
> where ids attach without changing the handoff format again. Worth a successor issue when
> Movement D comes up; I have not filed one, since the destination is already named in the
> campaign.

`.gzkit/insights/agent-insights.jsonl:1190`, 2026-10-18, the operator verbatim: *"what is the harm
that the ledger notes that an insight was recorded and references it? that is closer to either keep
or the campaign's future decision"*; selection *"Pointer + 3 fields (Rec.)"*; *"insights stay the
store [...] Movement D's ruling_issued may build on it."*

So the ledger was the ruled home from 2026-08-16. A stopgap store was built in its place with no
tracked successor, the pointer of 2026-10-18 stopped short of it, and the campaign parked behind the
drydock on 2026-10-20 while page rulings and the handoff corpus grew.

## decision · every decision is a typed ledger event, carrying its kind and the record it decides

Question, put open: is the model that every decision is a typed ledger event, an act that happened,
carrying when, by whom, the operator's verbatim words, its kind (design, or work selection and
priority) and the record it decides, with what it supersedes; the REQ, FIX, ADR or package pointing
at it; and handoffs, specification pages, R&D records and insights rendering it rather than copying
it? Operator, verbatim: *"yes, these should have been going to the ledger"*.

So a decision's home is the ledger, as Movement D designed. A record holds what is true now and
points at the decision that made it so; every other surface that shows a decision is a view of the
event. The settled-ruling corpus, the numbered page rulings and the operator-sourced insights are
the stopgaps it replaces.

**commissions:** 1 — proposed: the work package that builds Movement D's box (the typed decision
events with their kind and decided record, the verb, supersession fail-closed, the handoff and page
views rendered), admitted and initiated by the operator; 4 — the campaign's Movement D box amended to
this decision, on the operator's go.


## decision · every decision already recorded is carried onto the ledger, marked as carried

Question, put open: what becomes of the decisions already recorded (2,932 rows of the settled-ruling
corpus, about 450 numbered entries on the specification pages and the contract, 372
operator-sourced insights; *"RP-12 ruling n"* cited 885 times in `src/`)? Options put beside it: A,
frozen as dated records, no backfill, new decisions on the ledger from the verb's landing (W50's
*"Close, no backfill"* and W5's untouched spent ledger the precedents); B, every one booked now as a
ledger event citing its source and original date, each marked as carried and not the operator's
words where it is an agent's summary, or its provenance would be false; C, only those in force that
a live record or open order relies on, each checked against its source. Recommended A. Operator,
verbatim: *"b seems most prudent if the ledger is a source of truth. this is so in the spirit of
event sourcing."*

So the ledger becomes the one source of truth for decisions, past ones included. Each carried
decision is a new event appended now, never an edit of a row the ledger holds (W5 stands): it names
its source (the corpus row, the page and its entry, the insight's `ts`), its original date, and
whether its text is the operator's verbatim words or a summary written by another hand, which is
never presented as the operator's. The stores it carries from become views of the events, as the
decision above has every surface showing a decision.

Checked against standing rulings: W50 (*"Close, no backfill"*) closed the passage log in favour of
the maintenance record and does not reach decisions; W5 keeps the spent ledger untouched, and a
carried event appends. No contradiction.

**commissions:** 1 — the carry is part of the proposed work package that builds Movement D's box.


## decision · later work cites the record, which points at its decision

Question, put open: when code, a test or a doc relies on a decision, what does it cite? Options put
beside it: A, the record, which points at its decision: code cites what it implements (`REQ-` under
`@covers`, an ADR, a `RO-` or `WO-` order in its `Task:` trailer), the record names its decision
event, a selection decision is cited by no code and lives on the work event it moved, and the 885
*"ruling n"* citations in `src/` are repointed to records as they are admitted; B, the decision
event's id directly; C, both. Recommended A. Operator, verbatim: *"A"*.

## decision · the sub-ids are settled by the rulings above, and none survives as an identifier

T30's sub-ids, paused here by W51, need no new question: the rulings already made place every one,
and each place is a record with its own identifier. On their pages they stay dated citations.

| Sub-id | What it names | Its record, and the ruling that places it |
|---|---|---|
| O*n*; tranche *n*; R*n*, F*n* and T0 on RP-13 | a slice of a package's work | a repair or work order, `RO-`/`WO-nnnn` (W30, W31; W37 retires *tranche* and *act*); construction in a work package (*the drydock's construction is carried in work packages*) |
| act *n*, step *n* | an action | a task, `TASK-` (W22, W37); *act* only as a named act of a position |
| CO-*n*, change-order item *n* | a change to a package | a revision on the package's ladder, a ledger event (W27, W43) |
| F*n* on RP-7, hidden finding *n*, list-of-discrepancies line | a finding | a GHI, one discrepancy and one failure mechanism (*the GHI is the discrepancy's record*; *a discrepancy is one failure mechanism*) |
| ruling *n*, H*n* (held ruling), executive decision *n*, Q*n* | a decision | a typed decision event on the ledger, carried if past (the two decisions above) |
| refusal *n* | a witness-floor row: an obligation | a catalog REQ, or a FIX where built work fails one of record (2026-11-27) |
| open point *n*, open question *n* | a question not yet ruled | a question put at its owning order's opening (the contract's § Rulings of 2026-12-06, *When the contradictions are ruled*), its answer a decision event |

So no page coins a numbered unit from here on: a unit of work, a finding, a decision, an obligation
and a question each have their record. T37, the numbered page rulings, is answered by the same
decisions: a ruling is a decision, its home the ledger, and what it carries goes to its record.


*Forward note, 2026-12-07.* Superseded for live text by W90 of `docs/governance/drydock-taxonomy.md`
§ 9 (operator, verbatim: *"A. i don't want sub ids because they are ad hoc and vibed"*): no
page-coined sub-id stays as a citation in live text or code; each is rewritten to the record that
replaces it, the decision citations to the typed decision events of the work package row 1
commissions, which W91 brings into the drydock. Dated records keep their words with a forward map.

## decision · W44 and W46 to W50 stand against the separated model

Checked by the method of *W9 stands*, each against this run's decisions, `docs/governance/drydock-taxonomy.md`
§ 9 read in full 2026-12-06:

- **W44** (alarm and tripwire keep RP-10's senses; the census roles the MEL role field) meets
  nothing here. Stands.
- **W46** (construction, its package the work package, the kind `work`) is what *the drydock's
  construction is carried in work packages* builds on. Stands.
- **W47** (the operator rules, the agent acts through the skill; the floor and what safe mode never
  suspends named apart) meets nothing here. Stands.
- **W48** (the exit's re-run, then the handback, then the flag closing on the operator's
  return-to-service words; the subagent's dispatch report) meets *every decision is a typed ledger
  event*: the return-to-service words are such an event. Stands.
- **W49** (the briefing gates no work; the record is validated) landed 2026-12-05. Stands.
- **W50** (the passage log closes, no backfill) was checked against the carry of decisions above:
  it reaches the passage log, not decisions. Stands.

## source · W45's binding and ruling 301

`docs/governance/drydock-taxonomy.md` § 9, W45 (2026-11-24) · read 2026-12-06

> *The binding.* Options put: A, `data/maintenance_crosswalk.json` (owed to RP-12 O6 and O8)
> declares which personas may fill which positions, each dispatch record names both the position
> and the persona it was given, the persona files stop calling themselves roles, and
> `ROLE_PERSONA_MAP` becomes a reader of the crosswalk [...] Operator: *"A: Crosswalk + record"*.

`docs/governance/harbor-ro12-contractor-kit.md`, ruling 20 (2026-11-04) · read 2026-12-06

> Its rows live in `data/maintenance_crosswalk.json`, each carrying the term, its Part 0 column,
> the aviation, Navy and maritime names, the departure with its rejected synonym, and the ruling

`docs/governance/harbor-ro12-contractor-kit.md`, ruling 301 (2026-12-06) · read 2026-12-06

> So O8 builds the glossary and that verb in place of `data/maintenance_crosswalk.json` and its
> `docs/governance/` page, and ruling 21's term witness reads the glossary's entries where it read
> the crosswalk's rows; where rulings 20, 21 and 29 and the witness floor's row 12 say *crosswalk*,
> they read *the project glossary's drydock entries*.

Ruling 20 made the crosswalk a vocabulary: one row per term. W45 gave it a second job, which
personas may fill which positions, a binding the runtime enforces through `ROLE_PERSONA_MAP`.
Ruling 301 moves the vocabulary into the project glossary and names rulings 20, 21 and 29 and row 12;
it does not name W45. W45's binding is left pointing at a store ruling 301 retires, and the glossary
it would fall into holds terms, not bindings: the conflation of a term and a rule this run separates.


## decision · the persona-to-position binding is its own record, apart from the glossary

Question, put open with W45 and ruling 301 quoted: where does the binding of personas to positions
live, now that the crosswalk W45 named is retired into the project glossary? Options put beside it:
A, its own data record (a positions record such as `data/positions.json`, each position with its
obligation and the personas admitted to fill it), `ROLE_PERSONA_MAP` reading it and each dispatch
record naming both as W45 ruled, the glossary defining the words *position* and *persona*, W45's
*crosswalk* reading *the positions record*; B, a field on the position's glossary entry; C, back in
code, `ROLE_PERSONA_MAP` the authority. Recommended A. Operator, verbatim: *"A"*.

So W45 stands with its store corrected: a term lives in the glossary and a rule the runtime
enforces lives in its own record. W45 is otherwise unchanged.

**commissions:** 1 — proposed: RP-12 O8's scope revised to build the positions record beside the
glossary, admitted by the operator.

## decision · a FIX's source stands as ruled

W51 sent *a FIX's source* here. Checked by the method of *W9 stands*: W9 (*"A"*, 2026-11-22) has one
GHI yield many FIXes, each answering exactly one GHI; *the GHI is the discrepancy's record* makes the
GHI one discrepancy, measured against declared intent of record; the decision of 2026-11-27 has a
FIX answer a failure of built work to meet an obligation already of record. Read together: a FIX's
source is one GHI, and what it restores is the declared intent of record that GHI was measured
against. No two rulings contradict. Stands.

## decision · the frontier is empty

Recomputed from the subject after the decision above. The thirteen conflations of *the population,
as sampled* are each separated by a decision of this run or a ruling it checked: position and
persona, the craftsman, the reviewer and the QAI (W45, its store corrected above); `gz mx exit` and
return to service, the handback and the dispatch report (W48); the floor (W47); a ruling and what it
carries (*every decision is a typed ledger event*; *later work cites the record*); REQ, FIX and
`RepairReq` (W6, W18); repair and construction (2026-11-27; *the drydock's construction is carried
in work packages*); the discrepancy, the GHI, the line, the finding and the squawk, the GHI as report
and as work item, and the label namespace (2026-11-25); identifier and citation (*the sub-ids are
settled*). W51's inputs are each answered: T30's sub-ids and T37, W9's cardinality, a FIX's source,
the GHI's kind, the construction reading of RP-12's rulings, and W44 to W50. T31 to T36 and T39 are
the walk's, which resumes after this run closes (the contract's § Rulings of 2026-12-06, *Finding
5's order of work*).

## decision · at review, Movement D's package cites three hexagonal-specification rulings when proposed

Raised in the operator's review of the account (2026-12-06): three rulings of the hexagonal
specification run already bind how *every decision is a typed ledger event* and its carry are built,
and the account cited none of them: every ledger event type belongs to an entity
([`hexagonal-specification.md`](hexagonal-specification.md) § decision · every ledger event type
belongs to an entity, *"we will NOT  leave the ledger"*); widening a closed set needs a recorded
ruling, witnessed by a shrink-only baseline (§ decision · widening a closed set needs a recorded
ruling), which a new decision event type is; and rebuilding never validates, each tightened rule
declaring its strategy for old state (§ decision · rebuilding never validates, *"go with
recommendations"*), which governs the carry of every decision already recorded. None contradicts this
run's model. Question put: cite them now in the account, or when Movement D's package is proposed.
Operator, verbatim: *"cite them when Movement D is proposed"*. Row 1(a) carries the citation forward.

## decision · at review, the relation of *ruling* to *decision* is put with the event's name

Raised in the same review: the word *ruling* is kept and given a glossary-level definition (operator,
2026-11-30, *"even with "ruling," it needs glossary-level definition so use is defined and
consistent"*; the DDD run's Q8, *"A: Keep, define (Rec.)"*), while this run retires only the numbered
unit *ruling n*. Once the decision event exists, the glossary must say how a ruling relates to a
decision; the agent's reading, unruled, is a decision whose text is the operator's verbatim words.
Question put: now, or when Movement D's event name is proposed. Operator, verbatim: *"when Movement
D's name is proposed"*. Row 1(a)'s package puts both together.

## decision · at review, rows 4, 5 and 7 have their placement put at each row's go

Raised in the same review, against the contract's seal and ruling C of 2026-12-06 (additions after
the freeze count as planned only where their ruling placed them in a drydock order; the rest become
GHIs): row 1 is placed in the drydock by finding 5, but no ruling places rows 4 or 5 in an order, so
ruling C reads them as GHIs for civil rule unless the operator places them (the agent's unruled
reading: 4(d) and 4(e) sit with row 1(a) and W35). Row 7 is a contradiction between texts rather than
an open choice: W15 opens the documentation R&D after the walk and inside the drydock, and the seal
forbids an R&D run before exit except to repair a blocking finding; under ruling B it is put at its
owning order's opening. Question put: settle these now, or put each at that row's go, since sign-off
executes no row. Operator, verbatim: *"yes"* (to waiting for each row's go).

---

## Disposition map

| # | Disposition | State | What | Reason |
|---|---|---|---|---|
| 1 | catalog, packages, orders and decision records | commissioned | proposed, not initiated: (a) a work package building Movement D's box as decided here: typed decision events carrying their kind (design, or work selection and priority), the record each decides, whether the text is the operator's verbatim words, and what each supersedes, fail-closed on an orphan; a verb; the handoff, specification-page, R&D and insight surfaces rendered as views; and the carry of every decision already recorded (2,932 settled-ruling rows, the numbered page entries, 372 operator insights) as marked events; proposed citing the hexagonal-specification run's rulings on entity-owned event types, closed-set widening and rebuilding, and putting the relation of *ruling* to *decision* with the event's name (decisions at review, above). (b) Each drydock package that holds construction split into a work package (`WP-`, `WO-` orders binding catalog REQs) beside its repair package, the return to service package carrying both kinds. (c) RP-12 O8's scope revised to build the positions record beside the project glossary (W45's store). (d) RP-12's list of discrepancies made a view over GHIs, the `DSC-` record retired and a find in the work filing a GHI (rulings 9, 172 and 178 to 181 meeting *the GHI is the discrepancy's record*) | the operator admits each package and initiates it, or not (IRON LAW); each is drydock work under the contract's test of 2026-12-06, since finding 5's clearing runs through it |
| 2 | GHI / direct fix | commissioned | the prompt audit's failure mechanisms, the run's test case, walked M1 to M51 one at a time 2026-11-25 to 28, each mechanism one GHI as the walk reached it: M1 to M29 as #1357 to #1397 (M13 into #1375, M25 into #1346); M30 to M51 as #1399 to #1417, save M35 (carried by U10 under T10/W35), M47 (carried by diamond 2) and M49 (no defect). #1357, #1409 and #1412 stay open at 2026-12-06. Corrected 2026-12-06: this row had said M1 to M29 were all repaired and that #1398 carried M30 to M51; #1398 was withdrawn on the operator's word (*"the belay the ghi request"*) | done in the run on the operator's rulings (*"Rule family first (Recommended)"*, *"ty then m29, then drydock resumption"*); the walk reached M51 (`d4dea64c5`) |
| 3 | chore | not pursued | — | the staleness audit this run re-armed (*`last_reviewed` records a review*) is the restated-fact family's witness, so no new chore is warranted; revisit if `gz insights recurrence` shows that family past its threshold |
| 4 | control surface, rule, doc, skill, hook | commissioned | drafted on the operator's go: (a) the GHI's classification as ruled: one `class:*` label (behavior, process, life-cycle data) and one `found:*` label (six values), the lifecycle derived, the secondary labels retired (`eval-feedback` becoming `found:eval-feedback`, the trailer validator repointed in the same commit), patch release qualifying on `class:behavior`, security sensitivity read from the diff, the native close reason and `blockedBy`, `.gzkit/rules/gh-cli.md`'s allowed list widened, carried by `ghi-author`, `ghi-close` and `ghi-triage`; (b) *failure mechanism* and *family* as separated, `ghi-author`'s `## Class of failure` and `ghi-close` step 7b reworded; (c) `.gzkit/rules/skill-surface-sync.md` rule 6 and its scorecard row 33c in `docs/governance/advisory-rules-audit.md`, `last_reviewed` moving on a review only (carried together since M47); (d) `requirements-model.md` § 12 to W6's FIX and to *the drydock's construction is carried in work packages*, W32's *"the repair packages it carries"* reading *"the packages it carries"*; (e) the campaign's Movement D box amended to *every decision is a typed ledger event*; (f) Defect-fix routing's OBPI arm, which has no GHI destination, through the content skills; (g) W45's *crosswalk* reading *the positions record* where it stands in canon | each a surface stating a model this run separated; drafted on the go on this row |
| 5 | one-shot refactoring | commissioned | proposed program: the 885 *"ruling n"* citations in `src/`, and those in `tests/`, repointed to the record each relies on (a REQ under `@covers`, an ADR, an order), each as its record is admitted; sequenced behind row 1(a) and RP-12's REQ admission | *later work cites the record*; the operator selects its route |
| 6 | no action | commissioned | no stored severity axis; readiness and urgency per-run readings of triage; no stored route on a GHI; family never stored on a GHI; organization issue types not used | each decided in this run with its reason: no reader (severity); changes every run (readiness); the coordinator decides under the alarm test (route); a reading with a locus (family); an adopter's administrator would have to add them (issue types). Revisit each on a reader appearing that needs it stored |
| 7 | further research | commissioned | named, not opened: the documentation R&D of W15 (2026-11-22, *"finish the taxonomy walk first, then open the R&D (this is most CERTAINLY dry dock fodder too, the vibe code kudzu is excessive and accelerating)"*), whose subject is the documentation tree's disorganization (2,030 pages, 124 flat governance pages, no governance index) | the operator opens it; W15's placement inside the drydock contradicts the contract's seal of 2026-12-06, and that contradiction is put at this row's go (decision at review, above) |

## Close

**Challenge restated.** Restated on purpose at the close, 2026-12-06. The run opened on why one
term or one record keeps carrying two or more concepts. Its answer is the mechanism: a session coins
or reuses a local unit (*act*, *tranche*, *ruling n*, a sub-id) with no designed home, and later
work builds on it by copying it. So the restated challenge is to give every concept gzkit's
governance carries one record and one home: the discrepancy in its GHI, the obligation in its REQ or
FIX, the unit of work in its package, order or task, the term in the glossary, the binding in its
own record, and the decision itself on the ledger as an event, every other surface its view, with
no page free to coin a numbered unit again.

**Frontier.** Empty, recomputed 2026-12-06 (*the frontier is empty*). T31 to T36 and T39 are the
taxonomy walk's, which resumes when this run closes.

**Review.** [`conceptual-model/review.md`](conceptual-model/review.md), written 2026-12-06 for the
operator to read before sign-off.

**Sign-off.** Funded, 2026-12-06. The account was reviewed with the operator in session, part by part
(the operator, verbatim: *"review it here with me"*), each part confirmed, rows 2 and 4 corrected
before it and three decisions taken at review (above). Operator, verbatim: *"fund"*. No row is
executed by the sign-off; each waits on the operator's go on that row, with its placement put then.
The taxonomy walk resumes at T31, opening on W26's settlement of *order*.

## What this record does not license

No ADR, OBPI, package, chore, GHI or rename is started by this run. The taxonomy walk stays
paused at W51, and no row of the disposition map carries the operator's go.
