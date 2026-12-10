<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# RP-6 specification — superseded canon corrected

> Named `RO-6` until 2026-11-03; `RP-6` replaces it in live text and `RO-6` stays its alias (contract § Rulings of 2026-11-03). The dated rulings below keep the name they were written with.


**2026-10-25. Status: specified; every open question ruled the same day.** Operator: **g0**. Repair order RO-6 of the [harbor pilotage drydock](harbor-pilotage-candidate-2026-10-15.md#repair-orders), serving every band. Nothing of RO-6 has landed.

## Settled by the record, not asked

- **The engineering-order rung retires** (operator, 2026-10-17: *"A, no separate document — retire the engineering order rung"*): in `identifier-migration-program.md:16`, `doctrine-merge.md:430` and `design-candidates.md:114,126`, with the same ladder rows' *"release → block"*, which the Release Package replaces.
- **PRD metadata is repaired, not rewritten** (Q-02): the frontmatter `date` and version brought in line with § 1 (*"Last Updated: 2026-10-18"*, *"Version: 0.4"*).
- **FR-006's wording** is ruled by the requirements model (line 271): *"'(Heavy only)' becomes 'for user-facing outcomes'"*.
- **INV-013 stays and leaves RO-6:** *"PRDs MUST be bound to Major versions"* is restated by today's semver ruling (RO-4: *"prd drives major"*), so nothing contradicts it.
- **Pool entries are intentions, not ADRs** (operator, 2026-10-25: *"they just aren't ADRs any longer … they live just fine as intentions, we can bring one down, and then parse it into the new forms as-needed"*): the requirements model's family D (*"pool and promotion"*, line 220) and its worked example (line 304) are corrected to say so: a pulled entry is parsed into the catalog's requirement forms, outcomes and REQs, on demand (operator: *"they can be parsed into what we use for requirements on deand and as needed"*). The pool's files and ids are not renamed; the ruling delays that work.
- **Items other orders now own leave RO-6:** `GovZero/releases/*` and `adr-lifecycle.md` (RO-4 tranche 4); `obpi-decomposition-matrix.md` (RO-5 ruling 9); `ADR-pool.identifier-ladder-migration.md` (a pool entry: an intention, left as is). The safe-mode doctrine's § The Release Package and `doctrine-merge.md` Part 0's Release Package term, which RO-4 ruling 1 contradicts, go to RO-4 tranche 4.

## Items RO-6 retires or corrects

INV-017 (*"Each ADR checklist item MUST map to exactly one OBPI"*, PRD:1122) against RO-5 ruling 8; INV-023 (*"Intent (ADR/OBPI) ↔ Code ↔ Docs"*, PRD:1128) against the general arrangement; FR-005a (PRD:387-406), frozen now rather than "at migration"; the IEEE README's § Currently prohibited (README:639-657) and phase table (:196-201), which predate Q-19 and RO-3; Q-18's *"Names are chosen later"* (OPEN-QUESTIONS:604); the GovZero docs of GHI #1188; a DISAGREEMENTS entry; a glossary.

## Rulings of 2026-10-25

1. **Purpose** (operator questions *"what are we retiring from those resources, and why would we retire anything?"* and *"why not just version the documents and move those documents to an archive or a branch?"*): nothing is deleted. RO-6 corrects documents agents read as canon where a newer ruling replaced what they say, so agents stop following the replaced rule.
2. **Undated live documents, dated archives** (operator, verbatim: *"yes, the link never going stale seems to be a strong argument - anything dated implies archival status"*): a live document keeps its undated path, so every link to it stays good, and carries a last-updated line; its superseded text is saved as a dated snapshot beside it (`<name>-<YYYY-MM-DD>.md`), and any dated document is archival. No branch (the standing no-branch directive). A wholly obsolete document becomes a dated snapshot with nothing live in its place. This replaces striking text in place.
3. **Docs consolidation is a separate tidy chore** (operator: *"we probably need some docs consolidation, which is another chore I think we need"*): it moves dated snapshots to the archive location, checks that no live document cites a snapshot as authority, and merges documents on one subject. Migrating the campaign editions, dated today and steered by `data/active_campaign.json`, is its first job, not RO-6's. Tracked as an insight until the chore is authored.

4. **The PRD is Approved** (operator, verbatim: *"B, it should have never stayed in draft for that long. Also, PRDs are always next-version targets: PRD-1.0, PRD-2.0, etc."*): `PRD-GZKIT-1.0.0` moves from `Draft` to `Approved` (the schema's enum is Draft, Review, Approved, Superseded), with its date and version repaired (Q-02). A PRD names the next major version it targets, as INV-013 and RO-4's semver rule already hold.

5. **FR-006 is reworded after RO-5's lane change, settled by sequencing:** RO-6 runs after RO-5 in the register, so the reword to *"for user-facing outcomes"* lands once lane is derived from the outcome.
6. **The glossary is `docs/examples/glossary.md`, settled by the research:** its *"Lite: 1 (ADR) + 2 (TDD)"* (:73) contradicts universal Gate 5, its OBPI-to-checklist tie (:91-92) and ADR-sized scorecard (:132) predate the catalog, and its *"Python 3.13+"* (:47) predates the 3.14 floor; the other candidate's one contradicted term moved to RO-4.
7. **DISAGREEMENTS: D-02 only** (selection *"A"*): its *"A0 CONCEDES"* (REQ identity sound under the hierarchical grammar) is noted as settled the other way by the requirements model and RO-2/RO-3 (sequential REQ ids independent of any ADR). D-01 and D-05 stay open research debates.

8. **GovZero: only what the drydock contradicts** (selection *"A"*): RO-6 corrects GovZero text today's rulings make wrong; GHI #1188, stale docs as a class with its per-file table and freshness witness, goes to the docs-consolidation chore and stays open until that chore exists (routing comment on the issue).

9. **The four skills are in scope** (selection *"A"*): `gz-status`, `gz-design`, `gz-plan` and `gz-adr-create` lose *"Names are chosen later"* and *"An ADR in flight may be revised to take more OBPIs"*, with `obpi-pipeline-control-rationale.md:114` and the control inventory JSON that carry the same sentence; each skill edit bumps its version and is followed by `gz agent sync control-surfaces`. *Amended 2026-12-10* (operator, verbatim *"A"*; the contract's § Rulings of 2026-12-10): a fifth skill, `gz-obpi-pipeline`, carries *"An ADR in flight may be revised to take more OBPIs"* and is in scope with the four (measured 2026-12-10; *"Names are chosen later"* is in the four alone).

## Tranches (for the contractor)

The contractor stops and waits on every structural question. Every correction follows ruling 2: the live document keeps its undated path and gains a last-updated line; the replaced text is saved first as a dated snapshot beside it.

1. **PRD.** INV-017, INV-023 and FR-005a corrected to the RO-5 structure; FR-006 reworded once RO-5 tranche 4 has landed; frontmatter date and version repaired and status set to `Approved` (ruling 4).
2. **IEEE and ladder records.** The IEEE README's § Currently prohibited and phase table brought up to Q-19 and RO-3; Q-18's *"Names are chosen later"*; the engineering-order rung and *"release → block"* in the ladder records; DISAGREEMENTS D-02 (ruling 7); the requirements model's pool wording (pool entries are intentions).
3. **Skills, glossary and GovZero.** The four skills (ruling 9); `docs/examples/glossary.md` (ruling 6); the GovZero text the drydock contradicts (ruling 8).

## Restoration (RO-6's list-of-discrepancies lines)

RO-6 changes text, not controls, so it expects few lines: any validator or test that pins a sentence RO-6 changes (the control inventory JSON is one) is a line, cleared before RO-6 closes.

## Witness

`mkdocs build --strict`; `gz validate --adr-status-fresh`; for each corrected document, its dated snapshot and last-updated line (ruling 2, in place of the row's retention maps).

## Revision of 2026-12-07 (W35)

W35's contract amendment, ratified 2026-12-07 (operator, verbatim: *"yes, ratified"*; the contract's
[§ Rulings of 2026-12-07](harbor-pilotage-candidate-2026-10-15.md#rulings-of-2026-12-07); the dated record
[`drydock-w35-amendment.md`](drydock-w35-amendment.md) § C). A revision, W27's rung; its ledger event is
booked when this package is minted. The taxonomy's word rules apply to this page's live text (*level*,
the noun *run*, the noun *block*, *package* and *freeze* never bare; bare *order* the order level; W26,
W53 to W58, W81, W83). The dated rulings above keep their words; this section is their forward note.

New scope:

- the charter's one Gate 5 (W36) with the line repair order's exception (W79) and its acknowledgement of
  an amendment (W42);
- the constitution: *Order* split into *standing order* and *tasking order* (W26); its *"which is return
  to service"* (U7); its maintenance visit (W46);
- the 2026-10-05 ladder: `identifier-migration-program.md` a dated record superseded by the level table,
  `ADR-pool.identifier-ladder-migration` withdrawn, *change proposal* and `ECP-` retired, `AGENTS.md`'s
  *"pool is an ADR kind"* corrected through the content skills (W38, U4, U5);
- the requirements model's pool wording: a pool entry is a feature package in draft status (W71). This
  replaces the settled point above, *"Pool entries are intentions, not ADRs"*, and tranche 2's
  *"pool entries are intentions"*;
- the classic ADR: id `ADR-nnnn-<slug>` under W17, `ADR-nnnn` resolving; states proposed, Current and
  Retired; counted by edition, `ADR-nnnn-nnn-<slug>.md` (W71, W75, W82, U14);
- the GHI sense of *work order* retired in `rnd-discipline.md`, `ghi-author`, `ghi-close` and
  `chore-class-system.md` (W39), with `rnd-discipline.md:300`'s *freeze* and Gate 5 rows (W58, W66);
- `doctrine-merge.md` (U1, U4, U5, U8, U9, U13) and the heavy-only Gate 5 texts (U12).

Corrections: *CO-1* and *CO-2* read *RP-6's revision of 2026-11-08* (W27).

*Forward note, 2026-12-07 (the W14 fold; the contract's § Rulings of 2026-12-07, item 14).* The
requirements model's pool and ADR wording landed with the fold: its records table, § The store and
decision 9 read the pool as draft-stage feature packages and the classic ADR as `ADR-nnnn-<slug>`
(W71, W75, W82, W87). The rest of this revision carries its lines on § List of discrepancies (W93).

*Forward note, 2026-12-07 (`RP-0002`'s opening; the contract's
[§ Rulings of 2026-12-07](harbor-pilotage-candidate-2026-10-15.md#rulings-of-2026-12-07)).* Held
ruling H2 of the classic ADR change orders narrows, operator verbatim *"A"*: the code that parses and
orders the decision id `ADR-nnnn-<slug>`, its short form and the edition reference `ADR-nnnn-nnn` is
`RP-0002`'s, in its identifier module. This package keeps the identity crossover, the point after
which authoring takes the new form and refuses a legacy one, landing with the authoring surfaces as
H4 rules.
