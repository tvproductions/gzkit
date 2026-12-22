---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-22T08:15:51Z'
agent: claude-code
session_id: 78f6615c-940a-4d8b-800e-9c741e31ee3e
continues_from: .gzkit/handoffs/20261222T074945Z-classic-adr-landed-rp5-next.md
---

## The Picture

### Tactical

The operator's larger-picture note is confirmed and booked. Nothing was built this session. Next, on the operator's word: RP-5, the work package, work order and task.

### Operational

The order is unchanged: RP-5, RP-12's repair path, RP-4, RP-14, RP-6's charter half, RP-11's close, RP-0's exit acts, then the stock-take, where remaining lines come to the operator one at a time. 46 contract lines block and 119 are open. The MX lease lapses about 2026-12-23T01:01Z.

### Strategic

gzkit now has an adopted charter: the comprehensive realization of the GovZero ALM, administering catalog, work, repair, release, governance, assurance coordination and continuity. The goal is two parts, the structure proven and then the old workflows fitted to it, and the exit still needs the full replacement taxonomy in place.

## Current State Summary

Session `78f6615c-940a-4d8b-800e-9c741e31ee3e`, after `20261222T074945Z-classic-adr-landed-rp5-next.md`. Nothing was built and no code, contract line or test changed.

- The operator brought a note, "The larger picture, for the gzkit session", drafted by a chat session. It was read against the contract's rulings of 2026-12-15 to 2026-12-22, the requirements model § 13.6 and the last three authored handoffs. The operator confirmed its standing line and the three readings below, and asked that it be booked here. Its text is carried whole under Important Context.
- A text search of the governance, design, R&D, insight and handoff records found no earlier copy of the charter, "claude runs the turn, we plan the turn", "max, all, comprehensive" or "two-part: structure/system and migration"; the ontology quote stood only in the chat handoff of 2026-12-21. This booking is their record.
- Three session-exit bookmarks (`20261222T080319Z`, `20261222T080335Z`, `20261222T080534Z`) are folded in. The first ends the session that wrote the predecessor; the other two belong to sessions `78a28305` and `23f802ef`, and no commit followed the predecessor's own. They name no work.
- No tests or `gz check` were run.

## Important Context

- How the note reads against later rulings, confirmed by the operator:
  1. Section 8's order of 2026-12-16 stands as amended on 2026-12-22: RP-6's ADR half moved up and is built, so RP-5 is next.
  2. Section 8's "one at a time" for remaining lines happens at the stock-take near the end ("Building, not ceremony", contract § Rulings of 2026-12-22). Real design choices still go to the operator as they arise.
  3. Section 3's "complete when attested" leaves W79 standing: a line repair order closes on the independent reviewer's confirmation (requirements model § 13.6, correction 5).
- The predecessor's Important Context still holds: a task runs only the tests it writes, heavier checks wait for the operator's call, and every report says what ran; a subagent's `gz` calls are refused; the refusal of `gz plan create` and `gz adr promote` waits for the exit.
- The predecessor's next steps number items from the purpose audit's uncommitted table; the authoring tool read them as GitHub issues and marked them settled. They are not issue citations, and the work they name is open.
- The MX lease runs to about 2026-12-23T01:01Z; renewal is on the operator's word through gz-mx.
- The note, verbatim:

> THE LARGER PICTURE, FOR THE GZKIT SESSION
> Drafted by a chat session from the records of 2026-12-12 to 2026-12-18.
>
> STANDING. Every section below is the operator's ruling. Sections 1, 2, 3
> and 8 rest on rulings already on record. On 2026-12-22 the operator
> adopted section 4's charter by letter and directed the rest adopted in
> full (verbatim: "a - max, all, comprehensive... move forward"). That
> covers the conduct in section 5 and the turn practice in section 6. Put
> this standing line to the operator to confirm when the note is booked.
> Where anything here conflicts with the operator's word today, the
> operator's word governs.
>
> 1. WHERE GZKIT SITS
> Operator, 2026-12-16: "It is the GovZero Software Engineering Ontology that
> facilitates an GovZero ALM." GovZero is the philosophy. The ontology is
> its conceptual foundation. The ALM is how the lifecycle is managed. gzkit
> is the comprehensive realization of that ALM, and GZ Lite is the
> lightweight one. gzkit is not GovZero. Do not build the philosophy, the
> research, or the other disciplines inside gzkit.
>
> 2. THE ONE GOAL AND ITS TEST
> Ruled 2026-12-12 and 2026-12-15: the whole work-structure ecosystem works
> end to end as one system, with the REQ as value and the TASK as doing at
> its heart. The test of done is one real piece of new work and one real
> repair, each run through every row of its column.
> Operator, 2026-12-18: "that's a two-part: structure/system and migration
> to it." First the structure is proven. Then the old workflows are fitted
> to it. Then the operator decides what remains.
> Operator, 2026-12-21: mx exit must emerge with the full replacement ALM
> taxonomy in place and ready to go.
>
> 3. MEANINGS THAT MUST HOLD IN CODE, NAMES AND DOCS
> The operator's answers of 2026-12-16:
> - The task is the unit of work. A requirement is not.
> - An ADR is a record of a decision. It authorizes nothing.
> - Maintenance is a fix or refit to something already delivered.
> - A work package groups work orders by purpose. A release package
>   describes a release increment and is tied to SemVer.
> - Fulfillment is a passed test, working code, and Gate 5 attestation.
> - Work is complete when fulfilled, operated by the human, and attested.
> Keep these apart: requirement and work; outcome and work package;
> decision and authorization; problem report and repair order; FIX and
> task; test result and human acceptance; verification and validation;
> satisfaction and progress; completion and release; planned release and
> actual release; derived state and authoritative record.
> The five corrections of Case 3 stand: the work package and work order
> division; the outcome specification with its OUT- identifier, approval
> and derived validation; the release package closing at release
> attestation with one release_recorded event; no construction states on
> the outcome; no self-close.
> Missing evidence is UNKNOWN. It is never SATISFIED.
> An ASR is a classification on a requirement. It is no new artifact and no
> fourth proof kind.
>
> 4. GZKIT'S CHARTER
> Adopted by the operator, 2026-12-22: "GZKit is the comprehensive
> realization of GovZero ALM, responsible for administering the development
> covenant, coordinating the engineering lifecycle, preserving
> authoritative project state, enforcing adopted governance obligations,
> and supporting human judgment over the conduct and completion of
> engineering work."
> gzkit administers seven things:
> - Catalog: admitted capabilities, outcomes, requirements and their
>   lifecycle.
> - Work: authorized feature packages, work orders, tasks and their
>   relationships.
> - Repair: defects, corrective work, maintenance obligations and
>   restoration.
> - Release: release composition, qualification, readiness and
>   authorization.
> - Governance: authority, transitions, conditions and exceptions.
> - Assurance coordination: required evidence, verification outcomes and
>   acceptance.
> - Continuity: current position, handoffs, unresolved decisions and the
>   authorized next action.
> Its ledger, gates and attestation stay local. Extract nothing now. A
> bounded context is not a repository or a package. Consume an outside
> instrument where one exists, as gzkit already does for mindload and
> mutation witness. A move out of gzkit succeeds only when it reduces
> gzkit's obligations.
>
> 5. FOUR FAILURES NAMED ON 2026-12-17, AND THE CONDUCT THAT ANSWERS EACH
> Adopted by the operator, 2026-12-22.
> - Accretion. Governed increments do not necessarily produce a governed
>   system. At the close of each repair package, state in the session what
>   the whole system now is, how this piece fits it, and what became
>   heavier.
> - Intent debt. Before adding a mechanism, state the purpose it serves in
>   the operator's words. If you cannot, do not add it.
> - Authority without understanding. The operator can hold every approval
>   and still lack the means to judge. Put each question so the operator
>   can explain the consequence, challenge it, redirect it, or stop it.
> - Verification theater. Report what ran and at what strength. A demoted
>   or skipped check is reported as demoted or skipped (GHI #1341).
> The operator holds stewardship of the system's purpose and coherence.
> Your part is to help the operator see how the pieces fit.
>
> 6. HOW A TURN RUNS
> Adopted by the operator as working practice, 2026-12-22.
> Operator, 2026-12-17: "claude runs the turn, we plan the turn."
> You record the completed move: where it started, what it aimed at, what
> changed, the evidence and its strength, deviations, open risks, and which
> decisions were the operator's and which were yours. Only the operator
> calls a turn boundary. Work from the move, the local authority and the
> constraints. Do not load unrelated history. Never withhold a fact that
> could change authorization, validity or scope.
> Before final verification of a package, answer five questions: what
> structural change was made, what was reused, what new complexity was
> added, what is deliberately incomplete, and whether anything found should
> make the operator reconsider.
> This is conduct. The handoff's form and schema do not change until the
> operator rules on a design.
>
> 7. THE QUESTION THAT PROVES EACH AREA
> - Catalog: can a missing parent, a changed promise, or a changed REQ set
>   keep its approval?
> - Work: can completion be inferred from an ADR, an unapproved scope
>   change, or a finished task alone?
> - Repair: can a repair escape its obligation, hide recurrence, or pass as
>   a new feature?
> - Controls: can a disabled, demoted, skipped or partial check be read as
>   full proof?
> - Release: can mutable contents or stale evidence stand as the attested
>   release?
> - Migration: does any live caller still write old state, bypass
>   authority, or strand in-flight work?
> - Handback: what still needs exceptional authority, and what can continue
>   after it?
> A green summary answers none of these. Show the record, the revision and
> the contrary case.
>
> 8. ORDER AND REMAINDER
> The order of work of 2026-12-16 stands, named by repair package. On
> 2026-12-17 the operator chose fewer stops and a narrower exit. Settle
> what canon or the code already answers. Batch the questions that are the
> operator's. A package whose remaining lines are all due by named events
> may travel open at handback. Bring every other remaining line to the
> operator one at a time.
> The rulings booked on 2026-12-21 stand beside this: canaries and mutants
> run only as chores on settled code at the operator's cadence; the
> contract and CI are renegotiated; Claude Code comes first; rules are
> fewer and applied by mode.
>
> 9. DO NOT
> Create a gate, validator, skill, record, ledger or identifier scheme the
> operator did not ask for. Reopen Case 3. Treat a strategic map or a
> research note as canon. Open a repository. Start an extraction.

## Decisions Made

- [operator-ruled] The note "The larger picture, for the gzkit session" is confirmed, every section the operator's ruling, and booked with three readings: the order of work as amended on 2026-12-22, remaining lines one at a time at the stock-take, and W79's line repair close left standing (verbatim: "yes").
- [operator-ruled] The note's sections 4 to 6 adopted in full on 2026-12-22, as the confirmed note quotes it (verbatim: "a - max, all, comprehensive... move forward").
- [operator-ruled] gzkit's charter, adopted 2026-12-22 (verbatim: "GZKit is the comprehensive realization of GovZero ALM, responsible for administering the development covenant, coordinating the engineering lifecycle, preserving authoritative project state, enforcing adopted governance obligations, and supporting human judgment over the conduct and completion of engineering work."). It administers catalog, work, repair, release, governance, assurance coordination and continuity; its ledger, gates and attestation stay local; nothing is extracted now.
- [operator-ruled] Conduct against four failures (accretion, intent debt, authority without understanding, verification theater), adopted 2026-12-22: at each repair package's close state what the whole system now is, how the piece fits and what became heavier; state a mechanism's purpose in the operator's words before adding it, or do not add it; put each question so the operator can explain, challenge, redirect or stop it; report what ran and at what strength.
- [operator-ruled] How a turn runs, 2026-12-17, adopted as working practice 2026-12-22 (verbatim: "claude runs the turn, we plan the turn."). Only the operator calls a turn boundary; the five questions are answered before a package's final verification; the handoff's form and schema do not change until the operator rules on a design.
- [operator-ruled] The goal is in two parts, 2026-12-18 (verbatim: "that's a two-part: structure/system and migration to it."): the structure is proven, then the old workflows are fitted to it, then the operator decides what remains.
- [operator-ruled] Where gzkit sits, 2026-12-16 (verbatim: "It is the GovZero Software Engineering Ontology that facilitates an GovZero ALM."): gzkit is the comprehensive realization of that ALM and is not GovZero.
- [operator-ruled] Meanings of 2026-12-16, as the confirmed note states them: the task is the unit of work and a requirement is not; an ADR records a decision and authorizes nothing; maintenance is a fix or refit to something already delivered; a work package groups work orders by purpose; a release package describes a release increment tied to SemVer; fulfillment is a passed test, working code and Gate 5 attestation; work is complete when fulfilled, operated by the human and attested.
- [operator-ruled] Limits: create no gate, validator, skill, record, ledger or identifier scheme the operator did not ask for; do not reopen Case 3; treat no strategic map or research note as canon; open no repository; start no extraction.
- [agent-chose] Carried the note whole in this handoff rather than as a new governance document, since the note asks for no new record.

## Immediate Next Steps

1. On the operator's word, start RP-5. Open it with how its lines serve the purpose, then build: the work package declaring an `outcomes` list, the four rungs, the catalog verbs after admission (edit, move, reopen, withdraw, setting `significant` and `decided_by`, the order-freeze lock, `validated` derived), the `edits` count, what an order binds and a task's parent and order, new work by work packages, the catalog forward rule fail-closed, the hand-written replacement case, and the `verified` state's writer.
2. Then RP-12, the repair path: the FIX, one proof path, the package close, the GHI close on its FIXes, the line repair order's close, `ENT-` per task, `edits` for `revision`, and AGENTS.md's defect-fix routing through the repair path.
3. Then RP-4 (Release Package and feature package), RP-14 (routing, and the refusal of new OBPI work at exit), RP-6's charter half, RP-11's close and RP-0's exit acts.
4. Renew the MX lease before about 2026-12-23T01:01Z if work continues, on the operator's word.

## Pending Work / Open Loops

- The predecessor's stock-take list, audit gaps and carried items stand unchanged; read them in `20261222T074945Z-classic-adr-landed-rp5-next.md` § Pending Work.
- The charter's words are recorded only in this handoff and the rulings store. Whether the PRD or RP-6's charter half carries them is the operator's to rule.
- `docs/governance/work-structure-draft.md` stays untracked, a review draft awaiting the operator.
- GHI #1341 (a demoted or switched-off check reports as passed) is open, and section 5 names it.

## Verification Checklist

- `uv run gz handoff rulings --search "larger picture"` returns the confirmation.
- `uv run gz handoff resume` names this file and reports 46 blocking and 119 open contract lines.
- `git status --short` lists only `docs/governance/work-structure-draft.md`.

## Evidence / Artifacts

- `docs/governance/harbor-pilotage-candidate-2026-10-15.md`
- `docs/governance/ieee/requirements-model.md`
- `.gzkit/handoffs/20261222T080319Z-session-exit-bookmark.md`
- `.gzkit/handoffs/20261222T080335Z-session-exit-bookmark.md`
- `.gzkit/handoffs/20261222T080534Z-session-exit-bookmark.md`
- `.gzkit/handoffs/rulings.jsonl`

## Shift Turnover

Composed from the ledger as it stood at 2026-12-22T08:15:51+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

3279 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
