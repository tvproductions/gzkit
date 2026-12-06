# R&D run — ddd-discipline

> Diamond 1 of the double diamond. This record defines the problem and names what is
> warranted; it produces no fan-out artifact and authorizes none. Opened 2026-12-06T01:55Z.

**Challenge.** DDD's language arm: why it lapsed, where the project glossary lives, how it
stays current beside TDD and BDD, and how it fits the hexagonal rule and the ontology. The
run is the one `design-amendment` Q8 commissioned and the `inspection-method` run's row 7
named *"the glossary's home"*. The operator's framing, verbatim:

- *"I think a ball was dropped here where I am under the belief that our DDD use/discipline
  is as active as our TDD and BDD."* (2026-09-27)
- *"We need option A to make up for this lapse."* (design-amendment Q8, 2026-09-27)
- *"you keep the need for a DDD run in both a h/o AND in the magna carta. I am NOT waiting
  for post 1.0 for that."* (2026-09-27)
- *"Pocock's CONTEXT.md system is good and worthy of appropration. He must have some naming
  convention for them, this is highly worthy of appropriate during the DDD design makeup."*
  (2026-09-27)
- *"all three"* — the term residue tracked as a GHI, O8's term witness widened to all of
  canon, and a glossary's-home R&D run (2026-11-30)
- *"even with "ruling," it needs glossary-level definition so use is defined and
  consistent"* (2026-11-30)
- *"Before O8 opens (Rec.)"* — the run's place on RP-12's path (2026-12-01)
- *"yes"* — open it now, after step 1 of handoff `20261206T013053Z` (2026-12-06)

<!--
HOW TO USE THIS FILE

Append entries as they resolve, in the middle of the conversation. Do not save them up
and write this file at the end — a record composed afterwards is a reconstruction.

Two entry kinds, and only two:
  ## source · <name>     a primary source, cited and quoted verbatim, never summarized
  ## decision · <what>    something settled in session, with the reasoning behind it

Sources come first. A name, a mapping or a claim about a text becomes a decision only after
the text has a source entry that was read. Material from an earlier dialogue is a source.

A decision may carry `commissions:` naming the disposition it warrants. There is no
plan-item kind — work is never commissioned without recorded reasoning.

Two things do NOT become entries here. They resolve outward, carrying this run's slug:
  a term    -> the project glossary; until its home is named, a decision entry here
  an insight -> gz insights remember

Keep the disposition map below current as decisions land, not at the close.
-->

---

## decision · the run is opened, after RP-12 O7 and before O8

Operator, 2026-12-06, asked whether to start the glossary's-home R&D run now, after reading
CI on the pushed head (handoff `20261206T013053Z`, steps 1 and 2), verbatim: *"yes"*.
Booked with `gz handoff decide` on that handoff. Step 1's reading: CI run 47593117223 on
`0ef950dfb`, ubuntu check and coverage-floor green, windows in progress; the
full-strength report's 578 findings are 576 `hexagon_tests` (as the handoff expected,
matching a local `GZKIT_MX_FULL_STRENGTH=1 gz validate --hexagon-tests` of 576 against the
same list) and 2 `sensitivity-floor-violation` carried from the prior run and tracked by
GHI #1189.

## source · the commission, in the Magna Carta

`docs/governance/build-to-1.0-campaign-2026-09-20.md` § Amendments, *2026-09-27 — an R&D
run on DDD discipline is pre-1.0 work* · read 2026-12-06

> - DDD's **language arm** has no mechanism. TDD has Gate 2 and `@covers`, BDD has Gate 4
>   and `features/`; ubiquitous language has no gate, validator or skill step.
> - Canon names **two glossary homes and neither is built**: PRD § 2.1 Ubiquitous Language
>   (17 terms, touched three times since creation on 2026-05-22), and the 2026-09-17 R&D
>   ruling's root `GLOSSARY.md`, which rested on the false premise *"no glossary surface"*
>   and was never created.

> **What is adopted.** An R&D run on DDD discipline is **pre-1.0 work**. It asks why the
> language arm lapsed, where the glossary lives, how it stays current beside TDD and BDD, and
> how it fits the hexagonal rule and the ontology. Its inputs include Pocock's `CONTEXT.md` /
> `CONTEXT-MAP.md` convention and its naming, marked by the operator as worth appropriating.

> Where a glossary lives, and
> whether `ADR-pool.ddd-domain-cascade` is promoted, are that run's questions.

The run's four questions and two named inputs come from here.

## source · the commission, in design-amendment Q8, and its sources

`docs/rnd/design-amendment.md` lines 408–540 (§ source *gzkit already has a glossary, in the
PRD* through § decision *Q8*) · read 2026-12-06

> **commissions:** a separate R&D run on DDD discipline (why the language arm lapsed, where
> the glossary lives, how it stays current beside TDD and BDD, and how it fits the hexagonal
> rule and the ontology). Only the operator can open it. The "amendment" term lands in the
> glossary once that run names the glossary's home.

> On "canonical": `CONTEXT.md` is Pocock's own convention, not a DDD standard. Evans's term
> for the shared vocabulary is *ubiquitous language*, and DDD names no file for it.

> What this guidance covers: where the domain model lives (the ontology) and what not to do
> (folder partitions). What it does not cover: the practice of keeping the ubiquitous
> language current during design.

These are an earlier run's sources and reading, entered here as a source: what that run
concluded is re-derived in this one. Its Pocock passage quotes
`docs/governance/mpas-appropriation-analysis.md`, which is itself an account of Pocock's
files, so the Pocock material is **secondary** until his own text is read. Evans's term is
asserted there without a citation; it is **unread** here.

## source · the glossary gzkit has: PRD § 2.1

`docs/design/prd/PRD-GZKIT-1.0.0.md` § 2.1 Ubiquitous Language · read 2026-12-06, in full

> <!-- gzkit-namespace glossary entries. Each entry conforms to UbiquitousLanguageTerm schema (ADR-0.0.43):
>      term, scope (cross-cutting | <bc-slug>), definition (≥10 chars), provenance (list of ADR IDs).
>      Backticked `gz-glossary-<term>` markers in prose resolve here. -->

Seventeen entries under three scopes: Cross-cutting (`rubric-dimension`, `rubric-finding`,
`evidence-citation`, `synthetic-memory`), Skill Evaluation (six), Governance Triage
(seven). Its history, `git log -L` over the section, run 2026-12-06, verbatim:

> 3efba51c4 2026-08-17 chore: update .gzkit (2 files), README.md, docs/design/adr, docs/design/prd +2 more (gz git-sync)
> 44982fc69 2026-05-23 chore: update .claude (3 files), .gzkit, data, docs/design/adr (2 files) +5 more (gz git-sync)
> 2e6056100 2026-05-22 chore: update .gzkit (2 files), docs/design/adr (32 files), docs/design/prd, docs/governance/GovZero (gz git-sync)

No touch since design-amendment read it on 2026-09-27. None of the terms the drydock has
ruled since (repair package, repair order, task, list of discrepancies, ruling) is in it.

## source · the drydock's vocabulary has its own ruled home, not yet built

`docs/governance/harbor-ro12-contractor-kit.md` ruling 20 (line 540) and the order table
(line 556) · read 2026-12-06

> 20. **The crosswalk's home is data with a rendered view, landed by RP-12** (operator,
> verbatim: *"A"*, 2026-11-04). [...] Its rows live in `data/maintenance_crosswalk.json`,
> each carrying the term, its Part 0 column, the aviation, Navy and maritime names, the
> departure with its rejected synonym, and the ruling; a page under `docs/governance/`
> renders them as a Layer 3 view. The JSON is the authority, as execution reads from JSON or
> code and a value in Markdown is illustrative, and the term witness reads its rows. The
> record held the crosswalk until the DDD-discipline run names the glossary's home; that
> run, once opened, may move it by its own ruling.

> | O8 | The crosswalk JSON and its view, the term witness, the four personas, `gz-repair-pipeline`, the gated surveillance dispatch | 20 to 24 |

`data/maintenance_crosswalk.json` does not exist on 2026-12-06 (`open` fails); O8 builds
it. This is why the run sits before O8: what it rules on the home decides where O8 lands
the crosswalk and what its term witness reads.

## source · the term residue this run was opened to settle

`docs/rnd/inspection-method.md` disposition row 7 (line 280) · read 2026-12-06

> Follow-on run: **the glossary's home**, the DDD-discipline run the gz-rnd skill already
> names, settling where a ruled term and its rejected synonyms live so a witness can read
> them; opened by the terms walk (*"all three"*).

GHI #1421 (*canon terms: retired and untaken names still live, the safe-mode prompt
first*), body read 2026-12-06, verbatim in part:

> The safe-mode prompt every session reads on every turn, `.claude/hooks/mx-awareness.py:80-85`:
>
> ```
> "still bind; every act is one commit with its trailer; what it "
> "breaks goes on the punch list"
> ```

The same prompt reached this session on every turn of 2026-12-06: the residue is live.

## source · what the R&D frame says a term does until the home is named

`docs/governance/rnd-discipline.md` § `term` and `insight` are not entry kinds · read
2026-12-06

> **The glossary's home is unsettled.** The only glossary today is
> [`PRD-GZKIT-1.0.0.md` § 2.1 Ubiquitous Language](../design/prd/PRD-GZKIT-1.0.0.md). The
> 2026-09-17 ruling named `GLOSSARY.md` at the repo root, on the false premise that gzkit had
> no glossary; that file was never created. The DDD-discipline R&D run decides the home
> [...]. Until it does, a run holds each term it lands in its own record as a `decision`
> entry, and that run collects them.

*"That run collects them"*: every term decision held in an earlier R&D record is this run's
input. Not yet inventoried.

## source · the whole cascade design, pooled: ADR-pool.ddd-domain-cascade

`docs/design/adr/pool/ADR-pool.ddd-domain-cascade.md` · read 2026-12-06, in full (483 lines)

> Codify a three-layer domain cascade with strict source-of-truth discipline and binding
> Gate-1 enforcement.

> - `## 2.1 Ubiquitous Language` — project-wide and per-BC glossary. YAML-renderable entries:
>   `term`, `scope` (cross-cutting | <bc-slug>), `definition`, `provenance` (ADR refs that
>   codified or refined the term).

> **Layer 3 (derived) — navigation views.** Three flat-file readable surfaces under
> `docs/design/domain/`: `glossary.md`, `bounded-contexts.md`, `context-map.md`. [...]
> **Never source-of-truth, never hand-edited.**

> **Marker convention (binding precedent for all future gzkit-namespace categories).**
> Glossary terms referenced in prose use backticked `gz-glossary-<term>` form.

> 8. **NLP / stemmed-match validator for glossary term resolution.** REJECTED during design
> dialogue: high false-positive rate; brittle; common words ('change' as 'code change')
> collide with domain terms

> 11. **Scope-minimization tension.** Minimal version (just `bounded_context:` frontmatter +
> Gate-1 validator) delivers ~20% of current scope at ~5x less effort. Operator overrode
> with 'EVERYTHING in scope for 0.0.43.'

> - [ ] OBPI-0.0.43-01: PRD § 2.1 / 2.2 / 2.3 schema + scaffolder + Pydantic —
> UbiquitousLanguageTerm, BoundedContextDeclaration, ContextMapEntry models

Thirteen OBPIs, all unchecked: Pydantic models, a new `domain` command group, `bounded_context:`
frontmatter on ADR/GHI/OBPI, fourteen ledger event types, two validator scopes, LLM-drafted
legacy mapping, two new skills, nine skill extensions, an AST cross-context import
enforcer, docs, and the PRD amendment. Its term entry carries no rejected-synonym field;
its resolution rule reads only explicitly marked tokens (`gz-glossary-<term>`), so it could
not refuse a retired word written plainly, the residue GHI #1421 counts.

Its history, `git log --diff-filter=AR` over its paths, run 2026-12-06, verbatim:

> b15d586da 2026-07-30 feat(foundation-sunset): execute the migration, populate, and re-sense (OBPI-0.34.0-04)
> R099	docs/design/adr/foundation/ADR-0.0.43-ddd-domain-cascade/ADR-0.0.43-ddd-domain-cascade.md	docs/design/adr/pool/ADR-pool.ddd-domain-cascade.md
> 2db3e5d24 2026-05-11 chore: update .gzkit, docs/design/adr (16 files), docs/governance/GovZero (gz git-sync)

Authored 2026-05-11 as foundation ADR-0.0.43; none of its OBPIs started; moved to the pool
by the foundation sunset on 2026-07-30 (*"Completed foundations stay; unstarted ones drop
to pool"*, campaign plan § 3). A first fact toward *why the language arm lapsed*: the arm's
whole mechanism lived in one all-or-nothing foundation package that never started, while
PRD § 2.1 to 2.3 were hand-filled to its schema with nothing reading them. A fact, not yet
the reason; the reason is a decision this run has not reached.

## source · PRD § 2.2 Bounded Contexts and § 2.3 Context Map

`docs/design/prd/PRD-GZKIT-1.0.0.md` § 2.2, § 2.3 · read 2026-12-06, in full

> <!-- Each entry conforms to BoundedContextDeclaration schema (ADR-0.0.43):
>      slug, purpose (≥10 chars), owner_persona (registered persona), lifecycle_state, dm_ref, introduced_in. -->

Two bounded contexts (`skill-evaluation`, `governance-triage`), each `dm_ref: _(none yet)_`,
and one context-map entry between them (`shared-kernel`). No context names the drydock,
the ledger, the airlock, the corpus or the handoff, though
`.gzkit/rules/hexagonal-architecture.md` names *"corpus / work / source"* as bounded
contexts (quoted in the design-amendment source above).

## source · canon on where an authority a witness reads may live

Root `AGENTS.md` § Governance doctrine surfaces · read 2026-12-06

> A value written in a Markdown doc is ILLUSTRATIVE, never authoritative. Execution reads
> thresholds, budgets, rosters and state from JSON or code.

Ruling 20 applied this to the crosswalk (*"The JSON is the authority, as execution reads
from JSON or code and a value in Markdown is illustrative"*). The cascade ADR, authored
2026-05-11, names PRD § 2.1 to 2.3, Markdown sections, as Layer 1 canon. The two disagree
on the form of the authority; recorded here, not yet ruled.

## source · Pocock's glossary convention and Evans's DDD Reference, at their primary hosts

Research report, verbatim: [`ddd-discipline/sources/pocock-evans-primary-texts.md`](ddd-discipline/sources/pocock-evans-primary-texts.md)
· landed 2026-12-06. Its primaries: `github.com/mattpocock/skills` at `f72828b19` (current)
and `006a52be2` (last `CONTEXT.md`-era); Evans, *Domain-Driven Design Reference* (2015,
CC BY 4.0), `domainlanguage.com/wp-content/uploads/2016/05/DDD_Reference_2015-03.pdf`.
Spot-checked 2026-12-06 by fetching the pinned docs page
(`docs/engineering/domain-modeling.md`), lines 58–61 verbatim:

> Start with one `GLOSSARY.md`. Count [bounded contexts](https://martinfowler.com/bliki/BoundedContext.html), not packages: a monorepo with twenty packages can share one language. Move to a `GLOSSARY-MAP.md` when the same word means different things in two pa[rts of the repo, and both meanings are right.]

> **Why is it `GLOSSARY.md` and not `CONTEXT.md`?**
> It was `CONTEXT.md` (and `CONTEXT-MAP.md`) until 1.3.0.

From the report, Evans, p. vi:

> **ubiquitous language**
> A language structured around the domain model and used by all team members within a bounded context to connect all the activities of the team with the software.

Evans, pp. 3–4:

> Recognize that a change in the language is a change to the model.

Pocock's entry format (`CONTEXT-FORMAT.md` at `006a52b`):

> - **Be opinionated.** When multiple words exist for the same concept, pick the best one and list the others under `_Avoid_`.

Pocock's docs page:

> And an unreviewed, agent-authored glossary is worse than none: it fills with confident claims that later sessions treat as true.

Three things bear directly on the challenge. **The input the operator named has moved:**
Pocock renamed `CONTEXT.md` to `GLOSSARY.md` in 1.3.0 (PR #1120, merged 2026-09-29), the
filename the 2026-09-17 ruling had already chosen for gzkit on other grounds. **The texts
split on the core model:** Evans binds a ubiquitous language to one bounded context and
names no glossary file; Pocock starts with one file and splits by context only when one
word carries two right meanings. **Neither covers what gzkit needs most:** a retired term
and the sweep of its old uses, review of a glossary edit, or a mechanical check (the
report's § *What the texts do not say*).

## source · canon on contexts and language since 2026-11-12: the hexagonal specification

`docs/governance/hexagonal-architecture.md` § Domain-driven design (lines 236–252) and
`.gzkit/rules/hexagonal-architecture.md` § The cascade & domain cohesion (binding) · read
2026-12-06, both in full for those sections; changed by `c409637da` (2026-11-12, *"the
canon page becomes the specification; the rule follows where overturned"*)

> - **Derivation order.** REQs and use cases are admitted to the requirements catalog first. **Subdomains** are
>   discovered in them, as sets of interrelated, coherent use cases (Khononov ch. 1). **Bounded contexts** are designed
>   over the subdomains, by the consistency of their language and by lifecycle (Khononov ch. 3).
> - **Ownership** does not split gzkit's contexts: gzkit has one human owner, and personas are not teams.
> - **The ontology depicts** the result. It does not define the domain.
> - **Earlier context lists are evidence, not canon.** gzkit's earlier statements of its contexts are read as evidence
>   when subdomains are discovered: the ontology subgraphs, the PRD's two contexts, the AirlineOps six, and the
>   design-pivot areas.

> - **The language** of gzkit's own domain is the drydock's ruled names for its records, not today's legacy ones.
> - **Still to be decided, on admitted REQs:** the list of contexts, the aggregates, and each ledger event type's
>   owner and new name.

The rule, binding consequence 8:

> 8. **Prefer subsumption to a parallel model.** One typed representation per domain
>    object, built on the kernel's bases; never stand up a second, differently-typed
>    representation of the same objects (differing-semantics-under-a-shared-name is the
>    drift). The ontology is a projection of that model, not a second one.

This overturns what the design-amendment source quoted from the rule on 2026-09-27
(*"gzkit's domain is **modeled as the ontology**"*; *"Bounded contexts are **subgraphs of
the ontology** (corpus / work / source)"*): that text is no longer canon. For this run it
settles three things by canon, which are therefore not put to the operator: gzkit's
bounded contexts are **not yet designed**, so no glossary can be split by them today;
PRD § 2.2's two contexts are evidence only; and the drydock's ruled names are the
language. Khononov is cited by the specification and **unread** here.

## source · the terms earlier R&D runs hold for this run to collect

Research report, verbatim: [`ddd-discipline/sources/rnd-term-inventory.md`](ddd-discipline/sources/rnd-term-inventory.md)
· landed 2026-12-06, byte-identical to the agent's output (`cmp`). Its counts line, verbatim:

> - **Read in full:** 137 of 137 text files. The 24 binaries were not read; their committed extracts were.
> - **Term entries found:** 250, numbered T1–T250 below. That figure counts borderline entries, each flagged.

Its own caveat, verbatim: *"Every other line number and quote is as the reading track
reported it and has **not** been independently re-checked. Treat those as reported, not
verified."* 36 lines were re-checked by its compiler; none here.

Glossaries already held, waiting on this run (§ 2), verbatim:

> - `renewing-vows/doctrine-merge.md:72`: "the glossary is held here until the DDD run names its home." `:364`: "> Held here until the glossary's home is named (the DDD-discipline run decides it)."

> - `contractor-kit.md:306-307` (repairer, inspector and restorer held), `:597` ("Terms held by this rule until the glossary has a home:"), and `:1052-1053` (the crosswalk's "home is the glossary's, unsettled until the DDD-discipline run names it; held in this record until then").

Twenty-eight terms ruled one way and later otherwise (§ 3), among them:

> 1. **work order.** [...] (c) is an explicit reversal in the R&D records. `inspection-method.md:254` records that `safe-mode-doctrine.md` lines 43, 52 and 90 still disagree

> 7. **return to service.** [...] Amended in place at `doctrine-merge.md:125-129`. The glossary row at `doctrine-merge.md:387` ("attestation (Gate 5) | return to service") was not amended.

> 19. **core.** [...] Not reconciled.

> 28. **Glossary home.** [...] Two things are called "the glossary" in Part 0.

What it shows, read against the challenge: the language arm did not stay empty while it
had no home. Terms were ruled in at least five places (PRD § 2.1, `doctrine-merge.md`
Part 0, the contractor-kit crosswalk, the vocabulary matrix, and run records), and when a
later ruling changed a term, the earlier store was not amended. Of the 28 items, most
are supersessions recorded in one place and left standing in another. Only a few are one
word carrying two meanings that each stand (*core* — the domain layer, `src/gzkit/core/`,
and Khononov's core subdomain; *route*), which is the split condition the Pocock source
names. A reading, not yet a decision.

## decision · Q1 — one project glossary holds every ruled term

Asked (the core model, after every source above was read): should gzkit's ruled
vocabulary live in one project glossary or several? Options put, verbatim labels:
**A: One glossary (Rec.)**, one authority holding every ruled term with its rejected and
retired synonyms and the ruling that set it, the crosswalk's rows becoming glossary
entries with their aviation, Navy and maritime names as extra fields, PRD § 2.1, Part 0's
table and the held R&D terms folding in, a term gaining a context field once contexts are
designed, and ruling 20 moved so O8 builds the glossary rather than a separate crosswalk;
**B: One per context**, Pocock's split form and Evans's one language per bounded context,
which waits on contexts canon says are not yet designed; **C: Crosswalk + glossary**,
ruling 20 as it stands beside a separate general glossary, the witness reading both.
Operator, by selection: *"A: One glossary (Rec.)"*. The operator's next message,
verbatim, *"ok, wait for the inventory"*, crossed the question; the inventory had already
landed and the question was built on it. Asked whether A stands, operator, verbatim:
*"A stands"*.

Reasoning. Contexts are not yet designed (hexagonal specification), so a per-context split
has nothing to split by; Pocock's own rule is to start with one file and split only when a
word carries two meanings that each stand, which the inventory finds for few words; and the
inventory's 28 re-rulings left standing in an earlier store are the drift a second store
would keep producing (rule 8, *"Prefer subsumption to a parallel model"*). The few
two-meaning words (*core*, *route*) are entries for the glossary to resolve, not grounds
for a second store.

Consequence, not yet commissioned: ruling 20's crosswalk becomes the drydock's entries in
the project glossary, so RP-12's page and O8's scope are amended once the glossary's form
and place are ruled. The commission is written then, with its text.

## source · the held glossary in Part 0: *The names*

`docs/rnd/renewing-vows/doctrine-merge.md` § The names (candidate glossary, drafted under
the go on row 4, 2026-10-10), lines 360–435 · read 2026-12-06, in full

> Held here until the glossary's home is named (the DDD-discipline run decides it). Each row
> carries its standing: **ruled** by the operator; **sourced**, a landed text supports the
> name; **term**, a plain or industry term with no text behind the mapping, usable as
> gzkit's own word and not cited as doctrine; **dropped**, withdrawn by a ruling or a
> source.

> | | session | *dropped*: "watch" | ruled 2026-10-10; the orders' noun is the position |

> | The ladder | pool ADR; feature ADR; OBPI; TASK; release | change proposal; engineering order; work package; task card; block | ruled 2026-10-05; "work package" and "task card" sourced (AC 120-16G), "engineering order" a term, "change proposal" and "block" in no landed source; migration at 1.0 |

Sixty-odd rows in seven registers (Command, Guidance, Configuration management,
Operations, Airworthiness, Safety, Assurance, Fielding, the ladder). Its *Standing* column
is the model's nearest precedent. Its ladder row still carries the 2026-10-05 names that
`repair-work-organization` superseded on 2026-11-03 (inventory § 3, item 2): the store was
not amended when the term was.

## source · the held crosswalk: the vocabulary matrix

`docs/rnd/contractor-kit/vocabulary-matrix.md` § A Positions and § B Documents and records ·
read 2026-12-06, in full for those sections

> | # | gzkit concept and canon | Navy (TUM, JFMM) | Civil aviation | Maritime and contract | Proposal | Standing |

> | B8 | **Punch list** (the operator's word; contract § Punch list). | [...] | **list of discrepancies**, each line a **discrepancy**, graded *blocks return to service* or *due by a named event*; a line takes root cause and corrective action only when it blocks return to service or recurs | ruled (2026-10-25, *"B′"*); *punch list* retired, unsourced |

> | B5 | **Task card.** [...] | **task card** | ruled (2026-10-05) |

Each row carries other traditions' names verbatim with citations, a proposal, a standing
with the operator's words, and a **liberty** where gzkit departs from the text. B5 still
reads *task card* ruled, which `repair-work-organization` dropped on 2026-11-03 (inventory
§ 3, item 3). A retirement is written in prose inside the Standing cell (*"punch list
retired, unsourced"*), with no field a witness could read.

## decision · Q2 — every entry carries its standing, its rejected synonyms and its retired names

Asked: now that one glossary holds every ruled term, what must each entry carry? Options
put, verbatim labels: **A: Standing model (Rec.)**, every entry with the term, a one- or
two-sentence definition of what it is, its standing (ruled, with the operator's verbatim
words, date and record; sourced, with the text; or plain term, gzkit's own word not cited
as doctrine), rejected synonyms each with why, and retired former names each with the
ruling that retired it, optional fields for other traditions' names with citations and the
departure from them, and a context once contexts are designed, the witness refusing
retired names and rejected synonyms; **B: Pocock minimal**, term, short definition and
`_Avoid_` list with provenance optional; **C: Ruled terms only**, operator-ruled terms
alone. Operator, by selection: *"A: Standing model (Rec.)"*.

Reasoning. The standing column is Part 0's own and the citations and liberty columns are
the crosswalk's, so A subsumes both held stores rather than replacing them. It separates
what the sources leave joined: a retired former name (once canon, retired by a ruling,
GHI #1421's residue) from a rejected synonym (never taken), and an entry the operator
ruled from one the agent wrote, which answers Pocock's warning that *"an unreviewed,
agent-authored glossary is worse than none"*. *Dropped*, Part 0's fourth standing, is not
an entry's standing under A: a dropped name is a rejected synonym or a retired name of the
term that won.

Terms this decision lands, held here until the glossary's home is named
(`rnd-discipline.md` § `term` and `insight` are not entry kinds): **standing**, an
entry's authority, one of **ruled**, **sourced** or **plain term** (Part 0's words,
except that Part 0 says *term*: *plain* is added because every entry is a term, and the
departure is recorded here);
**rejected synonym**, a name never taken for the concept, _Avoid_: *dropped* (as an entry
state); **retired name**, a name once canon and withdrawn by a ruling the entry cites.

## source · the check half is already ruled: the term witness over all canon

`.gzkit/handoffs/rulings.jsonl`, entries of 2026-11-30 · read 2026-12-06

> {"ts": "2026-11-30T10:51:25Z", "source": "20261130T105124Z-rp12-o6-task4-opened-inspection-method-funded-schedule-next.md", "text": "Track the term residue three ways: a GHI, O8's term witness widened to all of canon, a glossary's-home R&D run (verbatim: \"all three\")."}

With ruling 21 (`harbor-ro12-contractor-kit.md`, read above in the ruling-20 source's
context): the witness refuses a declared term resolving to no row, an undeclared use, and
any rejected synonym the rows hold, matching exact strings. So the language arm's *check*
is ruled; this run does not put it again. What canon did not settle is how an entry is
*written*.

## decision · Q3 — an entry is written only through a gz verb that books its evidence

Asked: how does a term, with the standing ruled in Q2, get into the one glossary, and who
may write it? Options put, verbatim labels: **A: Through a gz verb (Rec.)**, an entry or
change written only by a `gz` verb that records its standing's evidence (for *ruled*, the
operator's verbatim words, as `gz handoff decide` does; for *sourced*, the citation) and
books it on the ledger, any skill or run that settles a term calling it the moment the
term resolves, a hand edit to the glossary's data failing the witness; **B: Hand edit,
schema-checked**, direct edits with a shape validator and git history as the record;
**C: Compiled from rulings**, the glossary generated from term decisions in R&D records
and rulings pages. Operator, by selection: *"A: Through a gz verb (Rec.)"*.

Reasoning. This is the language arm's counterpart to TDD's `@covers` and BDD's
`features/`: the check (the witness) needs a write path it can trust, and gzkit already
writes Layer-2 state only through `gz` verbs (AGENTS.md § Behavior Rules: *"Write the
ledger only through `gz` commands"*). Under B a *ruled* entry can carry words the operator
never said, the fabrication pattern (`.claude/rules/agent-failure-modes.md`), with nothing
on the ledger to check them against; under C the 28 re-rulings mean the compiler picks
winners nobody ruled. Capture at the moment of resolution is Pocock's rule and gz-rnd's
(*"capture them as they happen"*), widened from R&D to every skill that settles a term,
as `rnd-discipline.md` already says the glossary is *"fed by all work"*.

Not decided here, and diamond 2's: the verb's name and shape, the event type, and how
the witness tells a hand edit from a verb's write.

## decision · the frontier confirmed after three recommended answers

The operator had taken the recommended option on Q1 to Q3, which the gz-rnd skill names as
a red flag, so the frontier was put back as a question: are these the right questions?
Put: (1) the glossary's place and form, (2) the fold-in of the 250 held entries and the 28
re-ruled terms, each conflict going to the operator, (3) the fate of
`ADR-pool.ddd-domain-cascade`, (4) a glossary-level definition of *ruling*, (5) why the
language arm lapsed, recorded as a decision, (6) the dispositions, chiefly ruling 20 and
O8's scope. Operator, verbatim: *"those are the right questions, proceed"*.

## source · the 2026-09-17 ruling on the place, and the line that guards it today

`.gzkit/handoffs/rulings.jsonl` (2026-09-17 entry) and `.gzkit/skills/gz-rnd/SKILL.md:92` ·
read 2026-12-06

> {"ts": "2026-09-17T01:56:54Z", "source": "20260917T015645Z-rnd-double-diamond-frame-and-adr-lifecycle-defects.md", "text": "`GLOSSARY.md` at repo root, following MPAS's CONTEXT.md in function; the name differs because `gz context <ADR-ID>` already holds the word (verbatim: \"yes ==> GLOSSARY.md at repo root\")."}

> are not entry kinds). Do not create `GLOSSARY.md`.

`data/` holds gzkit's JSON authorities (`data/instructions_files_budget.json`,
`data/guard_canaries.json` and some sixty others, listed 2026-12-06); no file there or in
`src/` reads a glossary.

## decision · Q4 — the authority is `data/glossary.json`; its view is the root `GLOSSARY.md`

Asked: canon fixes the authority as data execution reads and the Markdown as a generated
view; where do the two sit? Options put, verbatim labels: **A: data/ + root view (Rec.)**,
`data/glossary.json` beside gzkit's other data authorities and `GLOSSARY.md` at the repo
root generated from it, never hand-edited, freshness-checked like `adr-status.md`, PRD
§ 2.1 to 2.3 pointing to it, ruling 20's `docs/governance/` page becoming this view;
**B: data/ + docs page**, the view a `docs/governance/` page in the mkdocs site, no root
file; **C: data/ + both views**, rendered twice. Operator, by selection: *"A: data/ + root
view (Rec.)"*.

Reasoning. The 2026-09-17 ruling's false premise was the absence of a glossary, not the
place, so its place stands and only its form changes: the root file is a view, not the
authority. Pocock reached the same name independently (1.3.0), for the reason the 2026-09-17
ruling gave in gzkit's terms: *context* is taken. Canon on authority form (AGENTS.md
§ Governance doctrine surfaces) is applied, not re-ruled.

The glossary's home is now named, but it is not built. Until diamond 2 lands the
authority, the verb (Q3) and the view, a term still has nowhere to resolve outward to, so
runs keep holding terms as `decision` entries; the gz-rnd skill's *"Do not create
`GLOSSARY.md`"* and `rnd-discipline.md` § `term` and `insight` change when the glossary
exists, not before. The commission, with the amendments to ruling 20 and O8, is written at
the dispositions question.

## decision · Q5 — the held terms fold in by standing; every conflict goes to the operator

Asked: how do the held terms (250 entries across 137 R&D files, Part 0's table, the
crosswalk, PRD § 2.1's 17) get into the glossary, given 28 re-rulings and the inventory's
unverified quotes? Options put, verbatim labels: **A: By standing (Rec.)**, each held term
re-read at its record, never from the inventory's report, and entered by what the record
shows (a single uncontested operator ruling as *ruled*, citing the record and the words
booked there; sourced and plain terms with their citations; PRD § 2.1's agent-authored
terms as plain terms), every term with conflicting rulings put to the operator one at a
time and entered only on the operator's words, the verb recording each, no term ruled by
the agent; **B: Start empty**; **C: Re-rule everything**. Operator, by selection: *"A: By
standing (Rec.)"*.

Reasoning. A ruling the operator already gave and a record already booked is not asked
again (AGENTS.md § OPERATOR ECONOMY OF EFFORT, *"Consult canon before asking"*), so C
re-asks what canon answers; B leaves GHI #1421's retired names with no entries for the
witness to refuse. Re-reading at the record is required because the inventory is a
report whose compiler re-checked 36 lines of hundreds. PRD § 2.1's entries carry ADR
provenance and no operator words, so they are plain terms until ruled.

The fold-in itself, and the putting of each conflicting term, happen in diamond 2, after
the glossary and its verb exist; this run does not resolve the 28 here.

## source · canon on what adopters receive

`docs/governance/hexagonal-architecture.md` line 23 and lines 226–233;
`.gzkit/rules/hexagonal-architecture.md` § The cascade & domain cohesion · read 2026-12-06

> imposes one correct hexagonal design on itself and on its adopters.

> - **Proving ground.** rhea is gzkit's proving ground: the first adopter to build on the kernel.
> - **For adopters**, `gz init` lays down the hexagon for a new project:

> Hexagonal is the **second stage** of gzkit's architectural spine, not a standalone
> rule. The order is load-bearing for gzkit and every adopter project:

## decision · Q6 — an adopter gets gzkit's glossary read-only and its own, empty, beside it

Asked (opened by Q4: canon says what `gz init` lays down for the cascade's second stage
and nothing for its first): what does an adopter get? Options put, verbatim labels:
**A: Two layers (Rec.)**, gzkit's glossary shipped in the wheel as a read-only published
language, the governance terms an adopter's agents meet in `gz` output and canon, and `gz
init` laying down an empty `data/glossary.json` and root view for the adopter's own
domain, written through the same verb, the witness checking each against its own;
**B: Mechanism only**, the empty glossary, verb and witness, gzkit's terms staying in
gzkit's repo; **C: gzkit only, for now**, deferred to a follow-on run until rhea adopts.
Operator, by selection: *"A: Two layers (Rec.)"*.

Reasoning. The cascade is *"load-bearing for gzkit and every adopter project"* and `gz
init` already lays down its second stage, so the first cannot be gzkit's alone without
leaving the order broken for adopters. An adopter's project holds two models in fact,
gzkit's governance and its own domain, and a word such as *release* can mean a right thing
in each: the split condition both texts name (Evans, one language per bounded context;
Pocock, *"when the same word means different things in two parts of the repo, and both
meanings are right"*). Q1's one glossary is gzkit's own; it is not contradicted.

Term held here until the glossary exists: **published language** is *not* adopted for
gzkit's shipped glossary as a name. Evans's *Published Language* names an exchange format
between contexts, and the hexagonal-specification run rejected *published language* for the
ledger (inventory § 4); the shipped glossary is called **gzkit's glossary** in an adopter,
beside **the project glossary**. _Avoid_: *published language*, *shared kernel* (for it).
Evans's pattern text for both is **unread** here; the rejection rests on the earlier run's
ruling.

## source · the cascade ADR's stale citation is repaired; how pool ADRs are superseded

`docs/governance/agent-contract-rationale.md` lines 352–363 and the frontmatter of
`docs/design/adr/pool/ADR-pool.focused-context-loader.md`,
`ADR-pool.advisory-judge-surface.md`, `ADR-pool.evidence-vs-authority-doctrine.md` · read
2026-12-06

> Two more
>    constraints are designed but not yet pinned by anything: the DDD
>    cascade ([`ADR-pool.ddd-domain-cascade`](../design/adr/pool/ADR-pool.ddd-domain-cascade.md),
>    once cited as ADR-0.0.43)

> status: Superseded
> [...]
> promoted_to: ADR-0.28.0-focused-context-loader

The false sentence design-amendment recorded for tracking (*"are the structural floor that
the corresponding `gz validate` scopes pin mechanically"*) no longer stands; no defect to
route. Every pool ADR whose status is `Superseded` (eight listed by a `status:` search,
three read) carries `promoted_to:`: none has been superseded except by its own promotion.

## decision · Q7 — ADR-pool.ddd-domain-cascade is superseded, not promoted, and kept

Asked (the campaign's own question for this run): what becomes of the pooled cascade ADR?
Options put, verbatim labels: **A: Supersede, keep (Rec.)**, not promoted, its language arm
superseded by this run's rulings and its context arm by the hexagonal specification, the
file marked Superseded with pointers to both and kept as historical intake, its rejected
alternatives read as evidence in diamond 2, setting the precedent that a pool ADR can be
superseded by an R&D run and canon; **B: Promote, amended**, one feature ADR carrying both
arms; **C: Leave in pool**, untouched. Operator, by selection: *"A: Supersede, keep
(Rec.)"*.

Reasoning. Its language arm makes Markdown the authority, which AGENTS.md now forbids,
resolves only marked tokens, and has no rejected or retired synonyms; Q1 to Q6 replace it.
Its context arm puts bounded contexts in the PRD before any REQ is admitted, which the
hexagonal specification reverses (*"Bounded contexts are designed over the subdomains"*).
Left in the pool it is a second live design for the same surface (rule 8); promoted, it
re-creates the all-or-nothing package that never started. Kept, its fifteen rejected
alternatives stay readable: the NLP matcher it rejected is the reason the term witness
matches exact strings.

The marking needs a frontmatter shape no pool ADR has used (`superseded_by:` naming a
record and a page, not `promoted_to:`), so the commission is a disposition-1 proposal,
written at the dispositions question.

## source · *ruling*: the operator's flag, its reach, and the standard that cannot be read

GHI #1421 comments of 2026-11-30 (`gh issue view 1421 --json comments`) · read 2026-12-06

> Operator, 2026-11-30, verbatim: "even this "ruling," which shows up all over my projects (and seems to be an LLM-ism) is yet another informalism that has pervasively crept into the parlance and lexicon of this project. The STE would have something to say about this."

> Raw counts, 2026-11-30 (`grep -r -i -o -w "rulings\?" <dir> | wc -l`): `docs/governance` 4287, `src/gzkit` 2444, `.gzkit/skills` 241, `.gzkit/rules` 41, `AGENTS.md` 10. Numbered identifiers (RP-12's rulings 1 to 267, the contract's "Rulings of <date>" sections) and the handoff tooling's `[operator-ruled]` marker are among them, so a rename touches identifiers and tooling as well as prose.

> Operator, 2026-11-30, verbatim, after the comment above: "even with "ruling," it needs glossary-level definition so use is defined and consistent"

`docs/rnd/conceptual-model.md` lines 117–122 and § decision *the population, as sampled* ·
read 2026-12-06

> | ruling *n* | RP-3, 4, 5, 6, 7, 8, 11, 12, 13, 14, 15 numbered; RP-1, 2, 9, 10 bulleted | Local numbering per page, cited as "RP-12 ruling 43". It is not an id in any store; insight scopes hold the words. | No. Bulleted and numbered pages are mixed. |

> a ruling and
> the requirement, architecture choice, work organization or name it carries

`docs/governance/research_sources/asd-ste100-issue-9.md` and
`docs/design/adr/pool/ADR-pool.controlled-language-for-control-surfaces.md` line 158 · read
2026-12-06

> ## Cite-only entry — no extracted text, deliberately

> 5. **Approved-word dictionary — GATED, not scheduled.**

What ASD-STE100 says of *ruling* is therefore **unread and unreadable here**: its dictionary
is licence-gated and its text is deliberately not in the repository. No decision in this
run rests on it. The conflation the conceptual-model run sampled is the act (the operator
deciding a question put) carried under the same word as what it decides.

## decision · Q8 — *ruling* is kept, with one defined sense

Asked: the operator's acceptance for *ruling* is a glossary-level definition, whether the
word is kept or replaced; keep or replace? Options put, verbatim labels: **A: Keep, define
(Rec.)**, keep the word with one sense, never used for an agent's choice, `_Avoid_` *call*
and *decision* for this sense, revisit when the STE dictionary arm is unblocked and does
not approve the word; **B: Replace now**, choosing a replacement and sweeping about 7,000
uses, identifiers and tooling included, every candidate colliding (*decision* with R&D
entries and ADRs, *order* with repair order and campaign order, *determination* with FAR's
contracting officer's *"determinations and findings"*, vocabulary-matrix A1); **C: Defer to
STE**, leaving word and definition to `ADR-pool.controlled-language-for-control-surfaces`,
whose dictionary arm is *"GATED, not scheduled"*. Operator, by selection: *"A: Keep, define
(Rec.)"*.

Reasoning. The operator's acceptance is the definition, *"even with "ruling," it needs
glossary-level definition so use is defined and consistent"*, and C leaves it undefined
behind a gate with no schedule. B's replacement could not be checked against the standard
the operator named, because its text cannot be read here. The definition separates the
two things the conceptual-model run found joined: the operator's act, and the matter it
decides.

Term held here until the glossary exists, standing *ruled* on this entry:

- **ruling** — the operator's decision on a question put, booked with the operator's
  verbatim words, the question and the options put. It decides a matter (a requirement, a
  design, a name, a sequence) but is not that matter, and is cited by where it is booked.
  An agent's choice is never a ruling (the handoff's `[agent-chose]` stays distinct).
  _Avoid_ (for this sense): *call*; *decision*, kept for R&D `decision` entries and ADRs,
  which may hold no operator words. Revisit condition: ASD-STE100's dictionary arm is
  unblocked and does not approve the word.

## source · how questions are put to this operator

`docs/rnd/conceptual-model.md` § decision *this run favors the operator's input over the
agent's framings* (lines 164–176) and § decision *this run is not the DDD-discipline run*
(lines 178–183) · read 2026-12-06, after Q8

> Operator, verbatim, as the run opened: *"one thing that would help us is when yu favor my input
> over vibes or multiple choice vibings"*.

> The operator corrected it, verbatim: *"i
> didn't say exclusive, i said favor"*. So the operator's own words and model carry more weight
> than the agent's framings: a question leaves room for the operator's answer first, and the
> record carries that answer in their words. Options stay available, put beside or after the
> operator's input, never in place of it.

> the DDD-discipline run stays its own commission: related, still unopened, and
> recorded as a defect the same session (operator: *"leaving that rnd unstarted is not good"*).

## decision · a miss in this run's conduct: Q1 to Q8 were put as options first

Q1 to Q8 were each put as three options with a recommendation, through a selection
dialog, and the operator took the recommendation every time. The source above, recorded
as an insight in the conceptual-model run, says a question leaves room for the operator's
answer first, with options beside it. It was not read before Q1; it was found while
reading for Q9. The eight answers stand as the operator gave them, and the frontier was
confirmed in the operator's own words after Q3 (*"those are the right questions,
proceed"*); they are not re-put on the agent's motion. From Q9 on, each question is put
open, the operator's answer first, the agent's reading beside it. Whether any of Q1 to Q8
should be put again is the operator's to say.

The miss's coupled defect (gz-rnd § Interrogate asks for *"a recommended answer"* on every
question and never absorbed the source above) is recorded as insight `2026-12-06T03:29:10Z`
(type `defect`, scope `gz-rnd`).

## decision · Q9 — why the arm lapsed stays unruled; the glossary is needed regardless

Asked open, the operator's account first: why did DDD's language arm lapse? The agent's
reading was put beside it, not as options: three parts missing, not one (no home built, no
write path, no check), the one design that would have built all three being an
all-or-nothing foundation package that never started and was pooled by the sunset, and the
DDD-discipline run itself left unopened from 2026-09-27 to 2026-12-06. Operator, verbatim:
*"at this point, I a not sure. if we are serious about DDD, the this glossary is needed."*

So the cause is not ruled: the agent's reading stands as a reading, sourced by the entries
above and not cited as doctrine. What the operator ruled is the need. The question is not
carried on the frontier, because no disposition turns on it: every row below follows from
Q1 to Q8, each of which supplies one of the three missing parts the reading names.

## decision · row 1 — O8 builds the project glossary; the other three proposals are not admitted

Put open, the operator's call first, with the drafted row beside it: (a) RP-12 O8's scope
amended to build the project glossary in place of `data/maintenance_crosswalk.json`
(`data/glossary.json` with the Q2 entry, the generated root `GLOSSARY.md` with its
freshness check, the Q3 write verb, the crosswalk's rows as drydock entries, the term
witness reading the glossary); (b) the fold-in as its own repair order after O8, before
O9; (c) `ADR-pool.ddd-domain-cascade` marked Superseded; (d) adopter delivery after
return to service. The agent also named an alternative to (a): the glossary in its own
order ahead of O8. Operator, verbatim: *"a"*. Asked whether that meant (1) only item (a)
admitted, (b) to (d) not, or (2) (a) as written inside O8 with (b) to (d) still to rule,
operator, verbatim: *"1"*.

**commissions:** disposition 1 — RP-12 O8's scope amended to build the project glossary
as Q1 to Q4 rule it, inside O8, in place of the crosswalk JSON. The operator admits the
amendment; O8's opening is the operator's.

(b), (c) and (d) are not pursued; the operator gave no reason, and none is supplied here.
What that leaves, stated so a reader does not infer more: Q5, Q6 and Q7 stand as this
run's rulings with nothing commissioned to carry them; without (b) the witness has no
retired-name rows until a term enters through the verb by other means; without (c) the
pooled ADR stays a second, unbuilt design for the same surface.

## decision · row 1, amended — all four proposals admitted

The agent put those consequences back, with Q6 (adopters get nothing yet) beside them,
and asked whether (b) to (d) carried a reason or revisit condition, or stood bare.
Operator, verbatim: *"then do all"*. Read by the agent as admitting (b), (c) and (d) as
drafted, beside (a), and booked on that reading, which was stated to the operator for
correction. This amends the entry above; the entry stands as written.

**commissions:** disposition 1, as drafted in the map: (b) the fold-in (Q5) as its own
repair order after O8 and before O9; (c) `ADR-pool.ddd-domain-cascade` marked Superseded,
pointing to this record and the hexagonal specification (Q7); (d) adopter delivery (Q6)
as a package after return to service. Each order or package is opened by the operator;
this run opens none.

## decision · rows 2 to 7 — row 4 has its go; the rest stand as drafted

Put open, row 4 drafted beside it: (a) `gz-rnd` § Interrogate, the operator's answer first
with options beside (insight `2026-12-06T03:29:10Z`); (b) RP-12's page, ruling 20 amended
so the crosswalk's home is the project glossary, the text half of row 1(a); (c) the Magna
Carta, the 2026-09-27 amendment's run recorded as run; (d) once the glossary exists,
`gz-rnd`'s term rule and *"Do not create `GLOSSARY.md`"*, `rnd-discipline.md` § `term` and
`insight`, PRD § 2.1 to 2.3 pointing to the glossary, and the hexagonal rule's *"the
drydock's ruled names"* reading *the project glossary's ruled entries*. Operator,
verbatim: *"do all, ALL"*.

Read by the agent as the go on row 4, (a) to (d), and as accepting rows 2, 3, 5, 6 and 7
as drafted, the second *ALL* reaching past row 4 to the rows not yet put; stated to the
operator for correction.

**commissions:** disposition 4, (a) to (d) as drafted in the map. (d) is carried out when
the glossary exists, so it is written into O8's scope with the rest of row 1(a), not left
standing here.

Sequencing, by precedent rather than ruling: the inspection-method run was signed off
(*"fund"*) before its rows took their go and before ruling 267 landed on RP-12's page. So
row 4's edits are made after this run's sign-off, not before: a run killed at sign-off ends
there.

---

## Disposition map

<!-- Drafted 2026-12-06 after Q9; each State set on the operator's words, decisions *row 1* and *rows 2 to 7* above. -->

| # | Disposition | State | What (drafted) | Reason |
|---|---|---|---|---|
| 1 | catalog, packages, orders and decision records | **commissioned**, (a) to (d) — see the decisions *row 1* below | **Proposed:** (a) RP-12 O8's scope amended: in place of `data/maintenance_crosswalk.json` it builds the project glossary, `data/glossary.json` with the Q2 entry, the generated root `GLOSSARY.md` with its freshness check, and the Q3 write verb; the crosswalk's rows land as drydock entries (Q1, Q4); the term witness (ruling 21, widened by *"all three"*) reads the glossary. (b) The fold-in (Q5) as its own repair order after O8, before O9: each held term re-read at its record, each conflicting term put to the operator. (c) `ADR-pool.ddd-domain-cascade` marked Superseded, pointing to this record and the hexagonal specification (Q7). (d) Adopter delivery (Q6): gzkit's glossary shipped read-only in the wheel and an empty one laid down by `gz init`, as a package after return to service. | Q1 to Q8. The operator admits and initiates each, or not (IRON LAW). |
| 2 | GHI / direct fix | **not pursued** | Drafted: none filed. | GHI #1421 already tracks the retired-name residue and its sweep; the stale ADR-0.0.43 citation design-amendment recorded is already repaired (source above). |
| 3 | chore | **not pursued** | Drafted: none advised. | The language stays current by a write verb and a gated witness, not a cadence (Q3, ruling 21). Revisit if the glossary grows without shrinking: Pocock's test, *"gets shorter as often as it gets longer"*. |
| 4 | control surface, rule, doc, skill, hook | **commissioned**, (a) to (d); (d) on the glossary's existence | **Draft on go:** (a) `gz-rnd` § Interrogate: the operator's answer first, options beside (insight `2026-12-06T03:29:10Z`), now; (b) RP-12's page: ruling 20 amended so the crosswalk's home is the project glossary, now, coupled with 1(a); (c) the Magna Carta: the 2026-09-27 amendment's run recorded as run, its questions answered here; (d) when the glossary exists: `gz-rnd` § term and *"Do not create `GLOSSARY.md`"*, `rnd-discipline.md` § `term` and `insight`, PRD § 2.1 to 2.3 pointing to the glossary, and the hexagonal rule's *"the drydock's ruled names"* reading *the project glossary's ruled entries*. | (a) and (b) correct canon now; (d) changes only once there is something to point to (Q4). |
| 5 | one-shot refactoring | **not pursued** | Drafted: none. | The sweep of retired names across canon is GHI #1421's, driven by the witness once the fold-in gives it rows; the 28 conflicts are put in 1(b). |
| 6 | no action | **not pursued**, (a) and (b), recorded with their reasons | Drafted: (a) the lapse's cause, left as the agent's reading (Q9); (b) replacing *ruling* against ASD-STE100 (Q8). | (a) The operator is not sure and no row turns on it. (b) Revisit when the STE dictionary arm is unblocked and does not approve the word. |
| 7 | further research | **not pursued** | Drafted: none opened. | The questions this run opened are owned elsewhere: bounded contexts and ledger event names by the hexagonal specification's REQ-first path; *inspection at civil rule* already by `inspection-method` row 7. |

## Close

**Challenge restated.** Restated on purpose, 2026-12-06. The challenge opened as four
questions about DDD's language arm: why it lapsed, where the glossary lives, how it stays
current, how it fits the hexagonal rule and the ontology. Read against its sources it is
this: gzkit rules terms constantly and keeps them nowhere that can be checked. Five stores
hold them, none read by code, and a later ruling changes a term in one store and leaves it
standing in the others. The arm needs three parts at once (a home, a write path, a check)
and a population to fold in. Where it fits is settled by canon, not by this run: the
domain language is the drydock's ruled names (hexagonal specification), and contexts wait
on admitted REQs, so the glossary starts as one. Why it lapsed is not settled (Q9).

**Frontier.** Empty. Every question computed from the subject is answered (Q1 to Q9); the
cause is left as a reading with no disposition turning on it.

**Review.** The account is at [`ddd-discipline/review.md`](ddd-discipline/review.md),
written 2026-12-06. Sign-off is not put until the operator says they have read it. Asked to
read it, the operator, verbatim: *"show review"*; shown in full in session, then, verbatim:
*"yes, do, fund, go"*.

**Sign-off.** *"yes, do, fund, go"* (2026-12-06) — **fund**. Read by the agent as: *yes*,
the review is read; *fund*, the sign-off; *do* and *go*, row 4's edits made now, after the
sign-off, as the inspection-method precedent orders them. Row 1's orders and packages
await the operator's opening.

**Row 4 carried out, 2026-12-06, after the sign-off.** (a) `.gzkit/skills/gz-rnd/SKILL.md`
§ Interrogate and the `grilling` row: the operator's answer first, options beside it
(skill-version 0.10.0; mirrors synced by `gz agent sync control-surfaces`). (b)
`docs/governance/harbor-ro12-contractor-kit.md`: ruling 301 amends ruling 20 and carries
row 4(d) into O8's scope, and O8's row in the order table names it. (c)
`docs/governance/build-to-1.0-campaign-2026-09-20.md` § Amendments 2026-12-06. (d) waits
on the glossary, carried by ruling 301.

## What this record does not license

No ADR, OBPI, repair package, chore, GHI or canon edit is started by this run. It does not
move the crosswalk ruling 20 placed, until a decision here rules it and the operator gives
that row its go.
