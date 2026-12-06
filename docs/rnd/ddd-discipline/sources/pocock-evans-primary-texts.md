# Primary texts: Pocock CONTEXT.md convention and Evans on Ubiquitous Language, read 2026-12-06

Retrieval note: the system clock read 2026-12-05 when I fetched everything below. The heading uses the date you asked for. Both sources were read at their primary hosts. Neither host refused automated retrieval. I took Pocock's files as raw text from GitHub at pinned commits, and Evans's PDF from domainlanguage.com, extracted with `pdftotext`. In the Evans quotes, the PDF's soft-hyphen glyphs are written as plain hyphens. Nothing else was changed.

## Headline finding: the convention you are asking about has been renamed

`CONTEXT.md` / `CONTEXT-MAP.md` no longer exists under that name. Pocock renamed it to **`GLOSSARY.md` / `GLOSSARY-MAP.md`** in release 1.3.0. The rename commit is `d80fa0f` ("rename CONTEXT.md/CONTEXT-MAP.md convention to GLOSSARY.md/GLOSSARY-MAP.md"). It shipped in PR #1120, merged 2026-09-29. The rules themselves are almost unchanged. Below I quote the current text (main at `f72828b1963140a33111a18bb3c4c64ebac305bc`, committed 2026-12-05) and the last CONTEXT-era text (`006a52be23e0178375e083e30535fa8224471f3e`, the parent of the rename commit).

## 1. Matt Pocock: the domain glossary convention (`domain-modeling` skill)

### Primary files (pinned)

- Current skill: https://github.com/mattpocock/skills/blob/f72828b1963140a33111a18bb3c4c64ebac305bc/skills/engineering/domain-modeling/SKILL.md
- Current entry format: https://github.com/mattpocock/skills/blob/f72828b1963140a33111a18bb3c4c64ebac305bc/skills/engineering/domain-modeling/GLOSSARY-FORMAT.md
- CONTEXT-era skill: https://github.com/mattpocock/skills/blob/006a52be23e0178375e083e30535fa8224471f3e/skills/engineering/domain-modeling/SKILL.md
- CONTEXT-era format: https://github.com/mattpocock/skills/blob/006a52be23e0178375e083e30535fa8224471f3e/skills/engineering/domain-modeling/CONTEXT-FORMAT.md
- `grill-with-docs` (now just a two-skill wrapper): https://github.com/mattpocock/skills/blob/f72828b1963140a33111a18bb3c4c64ebac305bc/skills/engineering/grill-with-docs/SKILL.md. Its whole body: "Call the Skill tool twice, for "grilling" and "domain-modeling"."
- Consumer-side instructions: https://github.com/mattpocock/skills/blob/f72828b1963140a33111a18bb3c4c64ebac305bc/skills/engineering/setup-matt-pocock-skills/domain.md
- Docs page: https://github.com/mattpocock/skills/blob/f72828b1963140a33111a18bb3c4c64ebac305bc/docs/engineering/domain-modeling.md
- Changelog entry for the rename: https://github.com/mattpocock/skills/blob/f72828b1963140a33111a18bb3c4c64ebac305bc/CHANGELOG.md (PR #1120, commit `006a52b`)

### What the file is and is not (CONTEXT-era wording; the current text is identical with `GLOSSARY.md` in place of `CONTEXT.md`)

> `CONTEXT.md` should be totally devoid of implementation details. Do not treat `CONTEXT.md` as a spec, a scratch pad, or a repository for implementation decisions. It is a glossary and nothing else.

From the docs page (current):

> The `GLOSSARY.md` rule matters most, because it is the one that breaks in practice. **It is a glossary and nothing else.** Left unchecked, models treat "write to `GLOSSARY.md`" as permission to persist every answer you give, and the file turns into a running spec. This is the most-reported problem with the skill, across several models.

The skill also separates *maintaining* the glossary from *reading* it:

> (Merely *reading* `CONTEXT.md` for vocabulary is not this skill: that's a one-line habit any skill can do. This skill is for when you're changing the model, not just consuming it.)

### Entry format (CONTEXT-FORMAT.md at `006a52b`)

```md
# {Context Name}

{One or two sentence description of what this context is and why it exists.}

## Language

**Order**:
{A one or two sentence description of the term}
_Avoid_: Purchase, transaction

**Invoice**:
A request for payment sent to a customer after delivery.
_Avoid_: Bill, payment request
```

Rules, quoted verbatim:

> - **Be opinionated.** When multiple words exist for the same concept, pick the best one and list the others under `_Avoid_`.
> - **Keep definitions tight.** One or two sentences max. Define what it IS, not what it does.
> - **Only include terms specific to this project's context.** General programming concepts (timeouts, error types, utility patterns) don't belong even if the project uses them extensively. Before adding a term, ask: is this a concept unique to this context, or a general programming concept? Only the former belongs.
> - **Group terms under subheadings** when natural clusters emerge. If all terms belong to a single cohesive area, a flat list is fine.

One rule was added later in the current GLOSSARY-FORMAT.md (commit `2b7ab8c`, 2026-11-25):

> - **Bold other glossary terms inside a definition.** When a definition mentions another term, write it as `**Order**`, and let the sentence around it say how the two relate.

The current example shows the effect: "A request for payment for an **Order**, sent to its **Customer** after delivery."

### When and how it is updated

From SKILL.md, CONTEXT-era:

> ### Update CONTEXT.md inline
>
> When a term is resolved, update `CONTEXT.md` right there. Don't batch these up: capture them as they happen. Use the format in [CONTEXT-FORMAT.md](./CONTEXT-FORMAT.md).

> Create files lazily: only when you have something to write. If no `CONTEXT.md` exists, create one when the first term is resolved.

The skill also says how to challenge a term against the glossary:

> When the user uses a term that conflicts with the existing language in `CONTEXT.md`, call it out immediately. "Your glossary defines 'cancellation' as X, but you seem to mean Y. Which is it?"

From the docs page (current), "It's working if":

> - `GLOSSARY.md` changes **during** the conversation, not in a burst at the end.
> - `GLOSSARY.md` gets shorter as often as it gets longer.

### Naming and placement per bounded context; what the map does

From CONTEXT-FORMAT.md at `006a52b`:

> **Single context (most repos):** One `CONTEXT.md` at the repo root.
>
> **Multiple contexts:** A `CONTEXT-MAP.md` at the repo root lists the contexts, where they live, and how they relate to each other:

```md
# Context Map

## Contexts

- [Ordering](./src/ordering/CONTEXT.md): receives and tracks customer orders
- [Billing](./src/billing/CONTEXT.md): generates invoices and processes payments

## Relationships

- **Ordering → Fulfillment**: Ordering emits `OrderPlaced` events; Fulfillment consumes them to start picking
- **Ordering ↔ Billing**: Shared types for `CustomerId` and `Money`
```

> The skill infers which structure applies:
>
> - If `CONTEXT-MAP.md` exists, read it to find contexts
> - If only a root `CONTEXT.md` exists, single context
> - If neither exists, create a root `CONTEXT.md` lazily when the first term is resolved
>
> When multiple contexts exist, infer which one the current topic relates to. If unclear, ask.

The SKILL.md tree places each per-context glossary next to that context's code: `src/ordering/CONTEXT.md`, with `src/ordering/docs/adr/` for "context-specific decisions" and a root `docs/adr/` for "system-wide decisions".

When to split, from the docs page (current):

> Start with one `GLOSSARY.md`. Count [bounded contexts](https://martinfowler.com/bliki/BoundedContext.html), not packages: a monorepo with twenty packages can share one language. Move to a `GLOSSARY-MAP.md` when the same word means different things in two parts of the repo, and both meanings are right.

> Only split it with a `GLOSSARY-MAP.md` once the file is lean and still covers two domains that a reader would not want to hold at once. Splitting a bloated file gives you several bloated files.

### Naming conventions, and why the file was renamed

From the docs page (current):

> **Why is it `GLOSSARY.md` and not `CONTEXT.md`?**
> It was `CONTEXT.md` (and `CONTEXT-MAP.md`) until 1.3.0. The file is a glossary and nothing else, so `GLOSSARY.md` says so, and, as one reader put it, "with ai agents everything is [context](https://www.aihero.dev/ai-coding-dictionary/context)".

From the CHANGELOG (PR #1120):

> If you have an existing `CONTEXT.md` (or `CONTEXT-MAP.md`) from before this change, `git mv` it to the new name: the skills only look for `GLOSSARY.md`/`GLOSSARY-MAP.md` going forward.

How other work uses the vocabulary, from `setup-matt-pocock-skills/domain.md` (current):

> When your output names a domain concept (in an issue title, a refactor proposal, a hypothesis, a test name), use the term as defined in `GLOSSARY.md`. Don't drift to synonyms the glossary explicitly avoids.
>
> If the concept you need isn't in the glossary yet, that's a signal: either you're inventing language the project doesn't use (reconsider) or there's a real gap (note it for `/domain-modeling`).

### Pocock's own caveats (docs page, current)

> And an unreviewed, agent-authored glossary is worse than none: it fills with confident claims that later sessions treat as true.

> Synonym control matters at naming boundaries: module names, table names, status enums, issue titles, CLI commands. It matters much less in ordinary prose.

The docs page also says the skill checks a term only against code, the committed glossary and ADRs. It does not look at issue-tracker history, so a naming collision settled in an old closed issue comes up again as new (open request: mattpocock/skills#717).

### Observations from the files (mine, not quoted)

- Pocock's own repo `GLOSSARY.md` contains `## Relationships` and `## Flagged ambiguities` sections. The format file does not list either. Commit `e7df78b` (2026-05-19) is titled "Removed relationships, example dialogue, and flagged ambiguities from CONTEXT.md template". So his repo's practice still goes beyond the template he publishes.
- Issue mattpocock/skills#1176 records a real migration gap. Repos set up before 1.3.0 kept a `CONTEXT.md` that the new skills no longer read, so a second glossary file appeared next to the old one. His later fix makes setup offer the `git mv`.

## 2. Eric Evans: *Domain-Driven Design Reference: Definitions and Pattern Summaries* (2015)

- Primary source: https://domainlanguage.com/wp-content/uploads/2016/05/DDD_Reference_2015-03.pdf. It is a 59-page PDF dated Mar 2015, retrieved with HTTP 200 as application/pdf. Landing page: https://domainlanguage.com/?p=39
- License, stated on the PDF: "This work is licensed under the Creative Commons Attribution 4.0 International License." Any repo copy needs attribution to Eric Evans / Domain Language.

### Definitions (p. vi)

> **ubiquitous language**
> A language structured around the domain model and used by all team members within a bounded context to connect all the activities of the team with the software.
>
> **context**
> The setting in which a word or statement appears that determines its meaning. Statements about a model can only be understood in a context.
>
> **bounded context**
> A description of a boundary (typically a subsystem, or the work of a particular team) within which a particular model is defined and applicable.

### Bounded Context (p. 2), the prescription in full

> Model expressions, like any other phrase, only have meaning in context.
>
> Therefore:
>
> Explicitly define the context within which a model applies. Explicitly set boundaries in terms of team organization, usage within specific parts of the application, and physical manifestations such as code bases and database schemas. Apply Continuous Integration to keep model concepts and terms strictly consistent within these bounds, but don't be distracted or confused by issues outside. Standardize a single development process within the context, which need not be used elsewhere.

### Ubiquitous Language (pp. 3–4), on where the language lives

> The terminology of day-to-day discussions is disconnected from the terminology embedded in the code (ultimately the most important product of a software project). And even the same person uses different language in speech and in writing, so that the most incisive expressions of the domain often emerge in a transient form that is never captured in the code or even in writing.

> Play with the model as you talk about the system. Describe scenarios out loud using the elements and interactions of the model, combining concepts in ways allowed by the model. Find easier ways to say what you need to say, and then take those new ideas back down to the diagrams and code.

The prescription in full:

> Use the model as the backbone of a language. Commit the team to exercising that language relentlessly in all communication within the team and in the code. Within a bounded context, use the same language in diagrams, writing, and especially speech.
>
> Recognize that a change in the language is a change to the model.
>
> Iron out difficulties by experimenting with alternative expressions, which reflect alternative models. Then refactor the code, renaming classes, methods, and modules to conform to the new model. Resolve confusion over terms in conversation, in just the way we come to agree on the meaning of ordinary words.

### How the language is kept consistent: Continuous Integration (p. 5)

> Institute a process of merging all code and other implementation artifacts frequently, with automated tests to flag fragmentation quickly. Relentlessly exercise the ubiquitous language to hammer out a shared view of the model as the concepts evolve in different people's heads.

### Context Map (p. 29), naming contexts across the project

> Identify each model in play on the project and define its bounded context. This includes the implicit models of non-object-oriented subsystems. Name each bounded context, and make the names part of the ubiquitous language.
>
> Describe the points of contact between the models, outlining explicit translation for any communication, highlighting any sharing, isolation mechanisms, and levels of influence.
>
> Map the existing terrain. Take up transformations later.

### Documents: the nearest passage (Highlighted Core)

Evans's only rule on how a written document changes is about the distillation document, not a glossary:

> When a model or code change affects the distillation document, it requires consultation with other team members. When the change is made, it requires immediate notification of all team members, and the dissemination of a new version of the document. Changes outside the core or to details not included in the distillation document can be integrated without consultation or notification and will be encountered by other members in the course of their work.

## What the texts do not say

- **Evans never prescribes a glossary file.** In the Reference, the language lives in code, diagrams, writing and "especially speech". No dedicated term-list artifact appears, and the word "glossary" does not occur in the PDF. Making the glossary file the store of the language is Pocock's addition, not Evans's.
- **Which one is authoritative is open.** Evans says the code is "ultimately the most important product" and that "a change in the language is a change to the model", to be followed by renaming code. Pocock makes the glossary file the thing every skill checks against, and only cross-checks it against code. Neither says what wins when the glossary and the code disagree beyond "surface it".
- **One project-wide glossary or one per context.** Pocock defaults to one root file. He splits only when "the same word means different things in two parts of the repo, and both meanings are right". He does not say how a term shared across contexts is kept in sync. His map records relationships and shared types, not shared terms. Evans requires one language per bounded context and explicit translation between contexts. He does not say whether those translations live in a document.
- **Where a context's glossary goes when the context is not a source directory.** Pocock's layout assumes each context is a `src/<context>/` folder. Neither text covers contexts that cut across directories, such as a governance vocabulary spread over docs, CLI and schemas.
- **Review and change control for glossary edits.** Pocock warns that an unreviewed agent-written glossary "is worse than none" but defines no review step. Evans gives a consult-and-notify rule only for the core distillation document. Neither says whether a glossary change needs sign-off, a record, or history.
- **Retiring terms.** `_Avoid_` lists rejected synonyms. Neither text covers a term that was canonical and then retired or replaced, or how references to the old term are swept. Pocock's own repo uses a "Flagged ambiguities" section for this, but his published template no longer includes one.
- **How often to update and how to catch staleness.** Pocock says "capture them as they happen" and that the file should shrink as often as it grows. He admits the guidance "is not yet strong enough to prevent the growth". Evans's answer to drift is Continuous Integration with automated tests to catch fragmentation. Neither proposes a mechanical check that the glossary matches its terms in code or docs.
