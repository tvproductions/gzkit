# The R&D discipline

> **Status: RULED.** Frame settled 2026-09-15 → 2026-09-17 across a multi-session design
> discussion. This record **supersedes in part** its own first edition (2026-09-15, *"Accept
> all six (Recommended)"*) — see § What changed from the first edition for exactly which
> rulings moved and why. Evidence:
> [`mpas-appropriation-analysis.md`](mpas-appropriation-analysis.md). The skill this
> specifies is [`.gzkit/skills/gz-rnd/SKILL.md`](https://github.com/tvproductions/gzkit/blob/main/.gzkit/skills/gz-rnd/SKILL.md).
>
> Operator framing, 2026-09-13, verbatim: *"the mpas appropriation is meant to generate a
> design discussion, not a wholesale onboarding."* And 2026-09-16, verbatim: *"also, we are
> appropriating mpas JUST for r&d."*

Three documents share the letters R&D and must never collapse into one another:

| Term | What it is |
|---|---|
| an **R&D run** | the activity — one governed exploratory session, possibly spanning several |
| an **R&D record** | that run's own document, one per run, at `docs/rnd/<slug>.md` |
| the **R&D discipline record** | *this file* — the single doctrine document governing all runs |

## The frame: a run is diamond 1

**An R&D run IS diamond 1 of the Design Council's double diamond — Discover and Define.**
It ends with the problem defined and a plan naming which fan-out artifacts are warranted,
closed by operator sign-off: kill or fund.

**Diamond 2 is producing those artifacts.** It happens downstream, by machinery that
already carries its own gates — the OBPI pipeline, `ghi-close`, the chore runner, direct
authoring. A run never enters diamond 2.

Three sources compose, each supplying what the others lack:

- **The Design Council** supplies the *shape* and the *gate apparatus*. Its Define phase
  "ends with a clear definition of the problem(s) and a plan for how to address this… ends
  in a project go-ahead through corporate level sign-off." That sentence is the whole of
  diamond 1's contract.
- **MPAS** supplies the *mechanics that run inside each diamond* — the interrogation
  mechanic, the entry-at-the-moment-of-resolution rule, the invocation-class invariant.
- **gzkit** supplies the *seven-way fan* (six until § Amended 2026-11-03), which neither source has, because neither begins
  destination-unknown. MPAS's every entry point is destination-typed before it starts.

Re-entry is native, not an exception: the primary source states that findings "can send
them back to the beginning of their diamond work."

> **A caution about secondary Double Diamond material.** The personas / empathy-map /
> affinity-map / Crazy-8s artifact vocabulary that circulates around the framework appears
> **nowhere** in the primary source; it comes from downstream UX vendor pages. Importing it
> into a governance repo would be furniture.

## Stopping conditions

Both diamonds carry MPAS invariant 4's pair — one mechanical, one human. They answer
different questions and neither substitutes for the other.

| | Mechanical | Human |
|---|---|---|
| **Diamond 1** | the frontier is empty **and** the challenge has been deliberately restated **and** every one of the seven dispositions carries a decision | the operator's **review** of one readable account of the plan, then **sign-off — kill or fund** (review added 2026-10-07, § Amended 2026-10-07) |
| **Diamond 2** | every row carries a disposition | the operator agrees convergence is reached |

**"Deliberately restated"** is satisfied by a restatement made on purpose at the close. It
does not require the challenge to have *changed*.

**Sign-off is a beat, not a boundary** (ruled 2026-09-17). It fires whenever diamond 1's
mechanical condition is met, in the session that met it or a later one. A run that outgrows
one session is carried by the **handoff** system, which already owns exactly that job —
inventing an R&D-specific session-boundary rule would duplicate it and would be a gate with
no mechanism, since nothing can make an operator wait a session. The property a mandated
boundary was reaching for — *does this record stand up to a cold read?* — is delivered
instead by the record being written throughout rather than composed at the end.

**Diamond 2's human condition is the operator agreeing convergence has been reached**, as
MPAS works. Operator verbatim, 2026-09-16: *"we would agree that we've hit convergence,
this is how mpas works."* The IRON LAW is **not** that condition. The IRON LAW gates who
may *initiate* artifact production; a stopping condition asks whether the work is *done*.
Substituting one for the other answers the wrong question.

## The record

One **R&D record** per run, at `docs/rnd/<slug>.md`, **written throughout the run and
finished at the end — never composed at the end.** MPAS is explicit that an entry lands "at
the moment it is resolved, in the middle of the conversation, rather than producing a tidy
glossary at the end."

### Entries: two kinds, and only two

The record **accretes entries**. It is not a form with sections waiting to be filled.

| Kind | Carries |
|---|---|
| `source` | a primary source — **cited, never summarized**, with its verbatim quotation |
| `decision` | something crystallized in session, with the reasoning that produced it, and, where the operator ruled it, the question, the options put and their verbatim words |

A `decision` may carry a **`commissions:`** field naming the fan-out disposition it
warrants. **A plan item is deliberately not its own kind** — that shape would let work be
commissioned with no recorded reasoning behind it.

Everything else is a **view over the entries**, derived and never separately authored:

- the **plan** is the set of decisions with `commissions:` set;
- the **seven-row disposition map** renders from those;
- the **sign-off one-pager** is derivable rather than written.

### `term` and `insight` are not entry kinds

They resolve *outward*, at the moment they resolve, carrying the run id as provenance:

- a **term** writes to the project glossary;
- an **insight** writes through `gz insights remember`.

The destination points back at the run. **The record never holds a copy** — a copy is the
duplicate state that Layer-3 views become when they shadow Layer-2 truth.

**The glossary's home is unsettled.** The only glossary today is
[`PRD-GZKIT-1.0.0.md` § 2.1 Ubiquitous Language](../design/prd/PRD-GZKIT-1.0.0.md). The
2026-09-17 ruling named `GLOSSARY.md` at the repo root, on the false premise that gzkit had
no glossary; that file was never created. The DDD-discipline R&D run decides the home
(design-amendment Q8, operator verbatim: *"We need option A to make up for this lapse."*).
Until it does, a run holds each term it lands in its own record as a `decision` entry, and
that run collects them. This is the one exception to "never holds a copy", and it ends when
the home is named.

### The disposition map: seven rows, two states

All seven rows are always present. Every one carrying a decision is half of diamond 1's
mechanical stopping condition, so an absent row is an unfinished run, not a tidy one.

| # | Disposition | The agent may |
|---|---|---|
| 1 | catalog, packages, orders and decision records | **propose only** — the operator admits each outcome and initiates each package, or not (IRON LAW; § Amended 2026-11-12) |
| 2 | GHI / direct fix | file via the `ghi-author` skill, on the operator's go for that row |
| 3 | chore | **advise only** — the operator directs admission |
| 4 | control surface, rule, doc, skill, hook | draft, on the operator's go for that row |
| 5 | one-shot refactoring | propose a program; the operator selects its route |
| 6 | no action | record it, with the reason |
| 7 | further research | name each follow-on R&D run the understanding opened: its subject and what opened it; the operator opens it (§ Amended 2026-11-03) |

**Row 4 includes the planning documents.** The Magna Carta
([`build-to-1.0-campaign-2026-09-20.md`](build-to-1.0-campaign-2026-09-20.md)), the roadmap
([`ROADMAP-GZKIT.md`](../design/roadmap/ROADMAP-GZKIT.md)) and the backlog are valid row-4
destinations. A run that changes sequencing or priority drafts that change as an amendment
there, on the operator's go. Operator verbatim, 2026-09-27: *"rnd is our grill-me and I
think acknowledging magna carta, roadmap, and backlog as valid additional docs changes
strengthens gzkit's guidance to an agent."*

**State is one of two values — `commissioned` or `not pursued`.** There is deliberately no
third `retained` state (ruled 2026-09-17). Where a finding is set aside but worth revisiting,
the **reason field carries the revisit condition**. Anything that deserves more than a
sentence routes to a **pool ADR** or a **GHI** — surfaces that already have lifecycles,
promotion ceremonies and validators.

The primary source does support a third state: Alessi archives set-aside projects and
revisits them "if trends change"; Yahoo retains out-of-scope findings "for future use." It
was declined because nothing would read the field and nothing would fire the revisit — a
`retained` row would record an intention with no mechanism, which is the
doctrine-declared-without-mechanism family the active campaign is trying to close. The
worked precedent is in-repo: `opencode` is "a future target, keep," and its durable record
is `ADR-pool.vendor-alignment-opencode`, not a field in a document.

### Where records live

`docs/rnd/**` is **excluded from the published site**, alongside `design/**`,
`proposals/**`, `lodestar/**` and `developer/**` — every directory on that list accumulates
and is artifact-shaped. Every piece of exploratory prose gzkit *does* publish
(`user/reference/genesis-transcript.md`, `user/reference/airlineops-exploration-verbatim.md`)
was placed in nav **by hand, one at a time**. Promoting a record stays available and costs
one nav line.

## Ledger events — designed, not built

An R&D run emits ledger events. Operator verbatim, 2026-09-16: *"yes to ledger."* Three of
them:

| Event | Fires |
|---|---|
| `opened` | at the start of the run |
| `sign-off` | at diamond 1's close |
| `run closed` | when the last commissioned row reaches its destination |

A run **killed at sign-off ends at two events**, not three. Operator verbatim: *"yes, closes
at sign-off."*

> **None of this is built, and the vocabulary must not be declared ahead of its producer.**
> Measured 2026-09-17: `src/gzkit/schemas/ledger.json` declares 76 event types and **no**
> `rnd_*` type among them. The `ledger-vocabulary-inertness` chore holds never-fired types
> to a shrink-only disclosure baseline and names the exact hazard — "a declared event type
> that nothing emits is vocabulary with no producer — it reads as a modelled fact and
> records nothing." **These three types land in the same change as the code that emits
> them, never before it.**

## The interrogation

- **Facts are the agent's job; decisions are the operator's.** Search canon and the
  codebase before asking. Dispatch research subagents for facts; do not block a round on
  them.
- **Ask one question at a time** (operator, verbatim: *"ask me the questions one at a
  time"*), each with a recommended answer and its tradeoffs. AGENTS.md § Operator Economy
  #2 already requires the recommendation; MPAS supplies the mechanism.
- **Never ask what canon answers** (AGENTS.md § OPERATOR ECONOMY OF EFFORT: "Consult canon before asking"). A settled matter
  presented as an open choice is a drift vector, not merely wasted tokens.
- **Research reports are primary sources.** Save each verbatim beside the record; never
  replace one with a summary.

## Invocation and the hard stop

These survive the first edition unchanged.

**Superseded 2026-10-25 — see § Amended 2026-10-25.** `gz-rnd` was operator-invoked only,
with `disable-model-invocation: true` making that mechanical. Operator verbatim, 2026-09-15: *"it is
operator-invoked, I think the sensing is a mistake because you'd need to deduce that an
exploratory session is meant to be R&D and I am not sure you'd do that realiably"*
(spelling preserved). The sensing arm is **out**.

**An offer is permitted** on four signals, seated in AGENTS.md or `.claude/rules/` rather
than in the skill: a paste of external material with no task attached; framing verbs; no
named artifact target; the subject is gzkit's purpose or shape. Operator verbatim: *"these
are compelling, I think an offer isn't too harmful either."*

**The run ends at the disposition map and executes nothing on its own authority.** Each row
names a **pre-declared** consultation point — pre-declared, never computed from agent
confidence (the Bainbridge finding in [`chore-class-system.md`](chore-class-system.md)
§ Consultation points). The stop lives in the skill file, which the run does not edit. This closes the MPAS failure where
`wayfinder`'s *"Plan, don't do"* was overridable by text the agent wrote into its own notes.

**Before proposing a classic decision record under disposition 1, ask the admission
question:** is the decision hard to reverse, surprising without context, **and** the result
of a real trade-off? If any is false, it is no decision record, and the finding routes to
disposition 2 or 4. Catalog outcomes, packages and orders follow the requirements model's
records and levels instead (§ Amended 2026-11-12).

**No namespace router.** A router over model-invoked disciplines adds a hop that MPAS's
invocation-class invariant exists to remove.

## The MPAS surfaces, named

**MPAS is appropriated JUST for R&D**, and only these surfaces. Inventory taken from
[`mpas-appropriation-analysis.md`](mpas-appropriation-analysis.md) § The source, as read,
which lists eight disciplines and nine orchestrators. **Everything not named below is not
appropriated**, and the reason is recorded — an unlisted surface is a decision, not an
oversight.

### Three disciplines, taken with named departures

The departures are the load-bearing part. Taking a mechanic whole, when gzkit canon already
rules the other way, is how an appropriation smuggles in a foreign posture.

| MPAS surface | What gzkit takes | What gzkit departs from, and why |
|---|---|---|
| **`grilling`** | the subject modelled as a **design tree**; the **frontier** computed as *"every decision whose prerequisites are already settled"*; a **recommended answer on every question**; recompute after each answer; the stopping condition *"the frontier is empty"* paired with the operator confirming shared understanding | **The batching.** MPAS asks *"the whole frontier in one numbered round"*. gzkit asks **one question at a time** — operator verbatim: *"ask me the questions one at a time."* The frontier still governs *which* question is askable next; it no longer governs how many are asked at once. |
| **`research`** | background agent → **primary sources** → one cited `.md`; sources cited, never summarized | **Where it lands.** MPAS writes *"where the repo already keeps such notes"*; gzkit writes the report **verbatim** under `docs/rnd/<slug>/sources/`, beside the run that commissioned it. |
| **`prototype`** | the throwaway probe, built only when talk cannot answer the question, closing on **a one-line verdict** | **The branch.** MPAS runs it on a `prototype/<name>` branch. gzkit forbids branches outright — operator verbatim: *"don't do that feature branch bullshit again."* The probe is built outside the mainline and discarded; no branch is created. |

### Two taken as technique and vocabulary, never as a skill

| MPAS surface | What gzkit takes | The fence |
|---|---|---|
| **`domain-modeling`** | its five inline behaviours — challenge against the glossary, sharpen fuzzy language, discuss concrete scenarios, cross-reference with code, update inline — its capture rule *"Don't batch these up: capture them as they happen"*, and its **`_Avoid_` convention** naming the rejected synonym beside the term that won | **It must not emit ADRs.** MPAS's `domain-modeling` writes `docs/adr/NNNN-slug.md` inline as decisions land. Under the IRON LAW an R&D run **proposes** disposition 1 and never initiates it. gzkit takes the glossary arm and leaves the ADR arm entirely. It is also **not a fourth R&D-scoped skill**: the project glossary is a foundational DDD surface, project-wide, fed by all work, with R&D one contributor among several. Operator verbatim: *"no, other routines use DDD in gzkit, DDD is foundational to gzkit, as are TDD, and BDD."* DDD is not an MPAS import and must never be described as one. |
| **`codebase-design`** | its fixed vocabulary — module, interface, implementation, depth, **seam** (credited to Michael Feathers), adapter, leverage, locality | A reference, not a sequence. A pattern, not a skill. |

### One orchestrator, taken as the shape of the run

**`grill-with-docs`, not `grill-me`.** `grill-me` is stateless — *"writes no files and leaves
no workspace behind"* — and emits nothing. `grill-with-docs` calls `grilling` and
`domain-modeling` together and **emits inline as decisions land**; the source calls it
*"strictly the better one"*, and it is the in-repo door. That is exactly the record
accreting entries and the disposition map maintained live. Operator verbatim: *"yes, so
that is consistent with grill-me-with-docs."*

### Not appropriated, and what already occupies the ground

| MPAS surface | Why not |
|---|---|
| **`wayfinder`** | The R&D-shaped one, and the closest rival to this design — but its core stop, *"Plan, don't do"*, was **overridable by text the agent wrote into its own notes**. gzkit puts the stop in the skill file, which the run does not edit. Its multi-session arm is the **handoff** system's job. |
| **`to-spec`** | gzkit specifies through OBPI briefs and REQs, durable and reconciled (`gz validate --brief-reconcile`). |
| **`to-tickets`** | gzkit decomposes through the ADR Feature Checklist → OBPI 1:1 mandate. |
| **`improve-codebase-architecture`** | the chore estate and `gz-tech-debt-review` hold this ground. |
| **`triage`** | `ghi-triage` holds it. Its `.out-of-scope/<concept>.md` output was declined outright: a rejection is a `not pursued` row in the disposition map, and a third rejection surface beside that map and the rulings store is duplicate state. |
| **`implement`, `implement-spec`** | diamond 2. The OBPI pipeline owns them, with its own gates. |
| **`tdd`, `diagnosing-bugs`, `code-review`** | already foundational here — TDD and BDD are gzkit's own, defect repair routes through § Defect-fix routing and GHIs, and review is the two-stage spec-reviewer + quality-reviewer dispatch. |
| **`handoff`** | gzkit's handoff system exists and writes **in-repo**; MPAS writes to the OS temp dir. The three-system fence governs the word. |

### Disposable working artifacts, durable outcomes

MPAS treats the spec and tickets as throwaway and keeps only the glossary and ADRs. gzkit's
ADRs and OBPI briefs are durable, attested and reconciled. The collision is real but narrow,
and the run must say which is which rather than inherit either posture:

- **disposable** — the probe from `prototype`, and any scratch produced inside the run;
- **durable** — the R&D record itself, its verbatim sources, every glossary term, every
  insight, and every artifact a commissioned row routes to.

## Naming collisions, fenced

gzkit already owns these words. An R&D run must not redefine them:

| Word | Already means |
|---|---|
| `brief` | an OBPI brief |
| `gate` | the five-gate covenant; **Gate 5 is the operator's attestation closing an order** (the charter defines it) |
| `freeze` | lock-down only, and always qualified: an order freeze. The sources also use it for *set aside*; do not import that |
| `work order` | the order level of new work, `WO-nnnn`; a GHI is a problem report |
| `CONTEXT.md` | `gz context <ADR-ID>` is a registered verb; a glossary file named `CONTEXT.md` collides with it |

**Three agent coinages were caught mid-session and retired.** Each was a wrong model
travelling under a new word:

- **`fan`** — smuggled *one-of-five* when the operator's own note says *any-or-all*.
- **`pinch`** — smuggled *one-way* when re-entry is native.
- **a section template for the record** — smuggled *compose-at-the-end*.

MPAS's own implementer advice covers the class: prefer pretrained metaphors to coined terms.
Follow the `domain-modeling` `_Avoid_` convention and name the rejected synonym alongside
the term it lost to.

## What changed from the first edition

The 2026-09-15 edition's six recommendations were accepted and then partly superseded by
the design discussion that followed. Reading that edition as current would reintroduce two
retired shapes.

| First edition | Now | Why |
|---|---|---|
| record at `docs/governance/rnd/<YYYY-MM-DD>-<slug>.md` | `docs/rnd/<slug>.md` | operator: *"maybe an area of docs that is rnd"* |
| **five required sections** | **two entry kinds**, accreting | the section template smuggled compose-at-the-end and was retired |
| five outcome classes plus take-no-action | **six dispositions**, all six always present | take-no-action is a disposition, not an exception to the list |
| Outcomes state: routed / proposed-awaiting-operator | **`commissioned` / `not pursued`** | two states; the reason field carries any revisit condition |
| first-class promotion deferred until three runs | **three ledger events, designed, unbuilt** | *"yes to ledger"*; the vocabulary lands with its producer |
| phases 0 / 1 / 2 / 3 / 7 | **diamond 1**, with those mechanics inside it | the phase list described the mechanics but not the shape or the gate |
| no glossary surface *(false premise: PRD § 2.1 existed)* | **the project glossary**, foundational DDD; home decided by the DDD-discipline R&D run | project-wide, fed by all work, not R&D-owned; `GLOSSARY.md` was named 2026-09-17 on the false premise and never created |

Unchanged: invocation class and the sensing-out ruling, the hard stop and its pre-declared
consultation points, the ADR admission question, no namespace router, MPAS appropriated
never onboarded, and the rule that an R&D run stands alone with no ADR.

## Amended 2026-10-07 — sources first, a resume step, a review before sign-off

**Status of this amendment.** Operator-directed, verbatim: *"step 1, and improve rnd skill"*.
The four rules below are the agent's drafting from the run that prompted them and are open to
the operator's line-by-line correction. They are carried by the skill at version `0.5.0`.

**What prompted it.** The run `renewing-vows` (`docs/rnd/renewing-vows.md`) was signed off on
2026-10-07 and reopened the same day. Operator, verbatim, in order: *"If you are "phantom"
running that skill now, then I want to do it properly. What is going on?"*; *"so, you have a
plan for the renewed vows material and we didn't review it?"*; *"well, what are we going to
do about the weaknesses? why did the rnd run turn out so poorly?"* The diagnosis is on the
insights file (2026-10-08T00:14:40Z, scope `gz-rnd:names-before-sources`). Its first cause:
the run's names and model were produced from memory in a free dialogue, staged, and imported
as decisions; research was then sent to confirm them. When the operator supplied four of the
texts, 8 of 55 names were contradicted or strained by what the texts say and 19 had no source.

**The four rules.**

1. **Sources before decisions.** A name, a mapping, an analogy or a claim about a text
   becomes a `decision` only after the text has a `source` entry that was read. Until then
   it is a hypothesis and commissions nothing. Material from an earlier dialogue enters as a
   `source`. The run looks first at what the project and the operator already hold, asks
   the operator for a file when a host refuses automated retrieval, and cites a secondary
   source as secondary.
2. **A ruling is recorded with its question.** A `decision` the operator ruled carries the
   question and the options that were put. An answer whose question is not on record is put
   again.
3. **Resuming is by invocation.** A later session continues a run only when the operator
   invokes the skill on the record. On re-entry the frontier is computed again from the
   subject, core model first; a list left by an earlier session is an input to it.
4. **Review before sign-off.** Before kill-or-fund is put, the agent writes one readable
   account of the whole plan at `docs/rnd/<slug>/review.md` and the operator says they have
   read it. The account is a view over the record's entries and holds no authority, which
   keeps § The record's rule that everything but the entries is derived.

**What this does not settle.** The offer rule this record says is "seated in AGENTS.md or
`.claude/rules/`" is still seated in neither, and `gz-session-handoff` still does not name
the invocation for an open run (insight 2026-10-07T08:56:56Z, scope
`rnd-discipline:offer-and-resume`). Both are the operator's to route.

## Amended 2026-10-25 — the agent starts the run

**Status of this amendment.** Operator-ruled, verbatim, in order: *"On rnd, BULLSHIT, if I
say we need it, then we need it and you start it."*; *"then change that skill description, if
you start rnd, and I don't wan it, I can always politely decline. I want that shit changed."*;
*"maybe the skill offers... do you want to start an rnd session for that?"*; *"OR, when I
call for it"* (spelling
preserved).

**What prompted it.** The operator called for an R&D run on the drydock contractors; the
harness refused the agent's start because the skill carried `disable-model-invocation: true`,
and the agent had already answered an earlier call by offering two ways to run it instead of
starting it (insights 2026-10-25T15:35:05Z, scopes `gz-rnd` and `vibe-coding-audit`).

**The rule.** `disable-model-invocation` is removed from `gz-rnd` (skill `0.6.0`). When the
operator says R&D is needed, the agent starts the run; the operator may decline, and a
declined run ends there. When the operator has not called for one but the four offer signals
above fit, the agent offers in one line, *"do you want to start an rnd session for that?"*;
the offer rule, unseated since 2026-09-15, is now seated in the skill. This supersedes the 2026-09-15 operator-invoked ruling in
§ Invocation and the hard stop, and rule 3 of the 2026-10-07 amendment (resuming is by
invocation). The hard stop is unchanged: it lives in the skill file, which the run does not
edit, and every row still needs the operator's go on that row.

## Amended 2026-11-03 — a seventh row, further research

**Status of this amendment.** Operator-ruled at the sign-off walk-through of the
repair-work-organization run (`docs/rnd/repair-work-organization.md`, decision *further
research is a seventh disposition*). Operator, verbatim: *"we are missing reframing/further
research option? one outcome of rnd is expository: we have a better understanding that now
opens up the need/opportunity for further research."*; then, on the options put, *"A, add row
7 further research"*.

**What prompted it.** That run's understanding opened a new question, design for service,
and the six rows had no place for it: rows 1 to 5 route into diamond 2, and row 6 records no
action. The reason field carries a revisit condition for something set aside; it does not
carry a question the run opened. § Still out of scope below was already this outcome, held
in prose with nothing tracking it.

**The rule.** Row 7, *further research*, names each follow-on R&D run the work opened: its
subject and the understanding that opened it. States stay `commissioned` and `not pursued`.
A commissioned row 7 opens a new run only on the operator's word, as § Amended 2026-10-25
starts any run; it never re-enters the run that commissioned it, which re-entry already
covers. Diamond 1's mechanical condition now reads seven rows. Records closed before this
amendment keep their six rows.

## Amended 2026-11-12 — row 1 names the requirements model's records

**Status of this amendment.** Commissioned by the hexagonal-specification run
(`docs/rnd/hexagonal-specification.md`), disposition row 4, on the operator's *"Commission row
4"* (2026-11-10), and executed on the operator's *"gz-rnd label"* (2026-11-12).

**What prompted it.** That run first drafted row 1 as a feature ADR per use case with OBPIs
per phase, following the row's label. Operator, verbatim: *"this entire system is meant to be
deprecated and superseded by the requirements catalog, the feature package, the work package,
the work order, and the release package ==> "ADR and OBPI""*. The row was redrafted on the
requirements model's records (`docs/governance/ieee/requirements-model.md` § The records,
§ 12): catalog outcomes and their REQs, the feature package, work packages (the mADR's
successor), work orders (the OBPI's successor), the Release Package, and the classic ADR as a
separate decision record.

**The rule.** Row 1 reads *catalog, packages, orders and decision records*. The agent still
proposes only: the operator admits each outcome and initiates each package, or not. The
admission question narrows to the classic decision record, the one record in the row it was
written for; that run's commissioned row 1 states it (*"The admission question applies to (f)
alone"*). Records closed before this amendment keep the label they were written under.

## Still out of scope

Each needs its own run:

- whether REQ acceptance criteria must fail at the base commit;
- a named expand–contract shape for system-wide refactors;
- whether handoffs should rank below continuing a session.

## What this record does not license

- **It starts no R&D run.** A run starts on the operator's call or an accepted offer (§ Amended 2026-10-25).
- **It does not declare ledger vocabulary.** The three event types land with their producer.
- **It does not pre-create `docs/rnd/`.** The first run creates it.
- **It does not change the IRON LAW or any canon.**
