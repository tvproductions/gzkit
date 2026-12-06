# DDD discipline — the account for review

> A view over [`../ddd-discipline.md`](../ddd-discipline.md), written 2026-12-06 for the
> operator to read before sign-off. It holds no authority: where it and the record differ,
> the record stands.

## The problem

gzkit holds that DDD is as foundational as TDD and BDD, but only DDD's model arm was live.
Its language arm had no home that was built, no write path, and no check. TDD has Gate 2
and `@covers`, and BDD has Gate 4 and `features/`, but nothing read a glossary.

Terms were ruled all the same, in at least five places: PRD § 2.1, the Part 0 table in
`doctrine-merge.md`, the contractor-kit crosswalk, the vocabulary matrix, and individual
run records. That makes 250 term entries across 137 files. When a later ruling changed a
term, the old wording stayed standing in the other stores: 28 terms are ruled one way in
one place and another way elsewhere. The retired names still live in canon (GHI #1421),
and so does the safe-mode prompt every session reads, which still says *punch list*.

The one design that would have built the arm, ADR-0.0.43, was all-or-nothing. It never
started, and the foundation sunset moved it to the pool on 2026-07-30. Why the arm lapsed
is not ruled. You said: *"at this point, I a not sure. if we are serious about DDD, the
this glossary is needed."*

## The model

- **One glossary** (Q1). One authority holds every ruled term. Contexts are not designed
  yet (hexagonal specification), and Pocock starts with one file, so gzkit does too. The
  crosswalk becomes the drydock's entries inside it.
- **Each entry** (Q2) carries:
  - the term;
  - a one- or two-sentence definition;
  - its **standing**: *ruled* (your verbatim words, the date, the record), *sourced* (the
    text) or *plain term*;
  - its **rejected synonyms**, each with why;
  - its **retired names**, each with the ruling that retired it.

  Optional fields: other traditions' names with their citations and the departure from
  them, and a context once contexts exist.
- **Written only through a `gz` verb** (Q3), which books its evidence on the ledger. A
  hand edit fails the witness. The check is already ruled (ruling 21, widened to all canon
  by your *"all three"*).
- **The authority is `data/glossary.json`. Its view is the root `GLOSSARY.md`** (Q4),
  generated from the authority, never hand-edited, and checked for freshness. This keeps
  the 2026-09-17 ruling's place, which Pocock's 1.3.0 rename reached independently.
- **The fold-in goes by standing** (Q5). Each held term is re-read at its record. Every
  term ruled in conflicting ways goes to you, one at a time.
- **Adopters get two layers** (Q6): gzkit's glossary, read-only, and their own empty one.
- **`ADR-pool.ddd-domain-cascade` is superseded**, not promoted, and kept (Q7).
- ***ruling*** **is kept and defined** (Q8).

## The names, with their standing

| Name | Meaning in this run | Standing |
|---|---|---|
| **project glossary** | the one glossary of ruled terms; in an adopter, the adopter's own | ruled (Q1, Q6) |
| **gzkit's glossary** | gzkit's glossary as an adopter receives it, read-only | ruled (Q6). _Avoid_: *published language*, *shared kernel*. The rejection rests on the hexagonal-specification run; Evans's own text for both patterns is **unread** |
| **standing** | an entry's authority: *ruled*, *sourced* or *plain term* | ruled (Q2). Sourced from Part 0's *Standing* column; *plain term* departs from Part 0's *term* |
| **rejected synonym** | a name never taken for the concept | ruled (Q2). Sourced from Pocock's `_Avoid_`. _Avoid_: *dropped* as an entry state |
| **retired name** | a name once canon, withdrawn by a ruling the entry cites | ruled (Q2). **Unsourced** in both primary texts, which leave retirement uncovered |
| **ruling** | your decision on a question put, booked with your verbatim words, the question and the options put. It decides a matter but is not that matter | ruled (Q8). _Avoid_: *call*, *decision*. Revisit when STE's dictionary is readable |
| `GLOSSARY.md`, `data/glossary.json` | the view and the authority | ruled (Q4). The file name is sourced from both the 2026-09-17 ruling and Pocock 1.3.0 |
| **term witness** | the check that refuses undeclared, unresolved, rejected and retired uses | ruled (ruling 21 and *"all three"*; not re-put) |
| **fold-in** | moving the held terms into the glossary | **unsourced**: the agent's word for Q5's act, not ruled as a name |
| **ubiquitous language**, **bounded context** | Evans's terms | sourced (DDD Reference, 2015, p. vi) |
| **core** | three senses: the domain layer, `src/gzkit/core/`, Khononov's core subdomain | **contradicted**, left for the fold-in to put to you |

## What each row produces

| Row | What it produces | State |
|---|---|---|
| 1 | (a) O8 builds the glossary in place of the crosswalk JSON: the authority, its root view and freshness check, the write verb, the drydock entries, the witness reading it. (b) A fold-in repair order after O8 and before O9. (c) The pooled cascade ADR marked Superseded. (d) Adopter delivery, after return to service. | commissioned. You open each order or package |
| 2 | Nothing new. GHI #1421 already tracks the residue | not pursued |
| 3 | No chore. A verb and a gated witness keep the glossary current, not a cadence | not pursued |
| 4 | (a) `gz-rnd` asks for your answer first, with options beside it. (b) RP-12's page gets a new ruling amending ruling 20 and O8's row. (c) A Magna Carta amendment recording the DDD run as run. (d) Once the glossary exists, the dependent edits, written into O8's scope | commissioned. The edits are made after sign-off |
| 5 | Nothing. The sweep is GHI #1421's, and the conflicts go into 1(b) | not pursued |
| 6 | The lapse's cause left as a reading; STE's view of *ruling* waits on its dictionary | not pursued, with reasons |
| 7 | No new run. Contexts and event names belong to the hexagonal specification | not pursued |

## Three things to know before you sign

1. **Q1 to Q8 were put options-first.** I hadn't read your recorded preference to give
   your own answer room first. You took my recommendation every time. From Q9 onward the
   questions were put open, and the skill defect behind the miss is recorded as an
   insight and fixed by row 4(a).
2. **Two answers were booked on my reading of them.** *"then do all"* (row 1, (b) to (d))
   and *"do all, ALL"* (row 4, plus rows 2, 3, 5, 6 and 7 as drafted). Each reading is
   written in the record so you can correct it.
3. **Row 1(a) and 1(b) make O8 bigger and add a repair order** to the drydock before the
   dock trial.
