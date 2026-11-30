# Inspection method — review

> A view over `docs/rnd/inspection-method.md`, written 2026-11-30 for the operator to read before sign-off. It holds no authority; where it and the record differ, the record governs.

## The problem

RP-12 O6 task 4 asked whether the controls whose red witness O1's and O3's dock trials had already inspected could be booked *accepted* now. Answering it showed there was no single inspection method. Each inspection had been ruled on its own:
- the red witness per control;
- the final inspection per order;
- the dock trial and the sea trial.

Applying them then drifted:
- The dock trial was mapped onto each order, when the JFMM holds it once per availability. The earlier run's decision cited DFARS alone.
- RP-12 put a trial on its first orders (ruling 27), then withdrew it from O5 on (ruling 201).
- The per-control red witness could not reach controls recorded on RP-12's page rather than the ledger (ruling 165).

As a result, *accepted* read differently from one row of § Mode Contract to the next.

## The model

| Level | Unit | What is done | Runs it | Inspects | When | Recorded |
|---|---|---|---|---|---|---|
| Fix | one control, code or model-oriented | a red-green pair: its test (or, for a skill or rule, its declared self-test) fails with the control broken and passes with it restored | the craftsman at restoration, as (V) | the QAI, one (I) review per pair, the control's acceptance event | at restoration on its repair order, at the latest by its repair package's return to service | the ledger |
| Order | one repair order (RP-12's O1 to O9 and every other package's repair orders alike) | the final inspection: record complete, tags cleared, surfaces restored, every fix point signed | — | the QAI, (I); the operator's Gate 5 follows | at close, or by the package's return to service where it was lacking | the ledger |
| Package | one repair package | return to service: a read of its orders' final inspections and Gate 5s, no second inspection; its controls' pairs signed by now | — | — | at the package's close | the ledger |
| Drydock | the whole drydock | the dock trial: every control altered during the drydock, its pair rerun mechanically as the system proof; then the sea trial (real work) | the crew | the QAI only on what changed after its package was accepted, and on packages closed before the method (RP-2, RP-3, RP-9); the operator judges the sea trial | before exit | the dock-trial package; sea-trial deficiencies as blocking lines |

Each task keeps its second-person reviews (spec and quality) throughout. Work done before the method takes what it lacks at the dock trial. A closure already given stands, and a finding becomes a blocking line, never an undoing.

## The names, and their standing

- **Red witness** (*ruled*, contractor-kit run; made concrete here as the **red-green pair**, *ruled*).
- **(V), second person, (I)** (*ruled*, contractor-kit run; *sourced*, JFMM I-2.3.3.1.j(3), TUM 1.6.2).
- **Final inspection** (*ruled*, C10 and RP-12 ruling 14; *sourced*, DFARS 252.217-7007(e)).
- **Return to service** (*ruled*, RP-12 ruling 14).
- **Dock trial** (*sourced*, JFMM ¶ 3.6.8.3.7, once per availability; *ruled* here at the drydock level). This **contradicts** the earlier run's *"a dock trial per job order"*, which this run amends.
- **Sea trial** (*ruled*, the contract's exit condition 10 and doctrine § Seaworthy).
- **The crew** (*sourced*, DFARS 252.217-7010(d)(1); *ruled* here as the dock trial's runner). This amends the earlier *"run by the restorer"*.
- **Repair order** (*ruled*, the strata ruling and RP-12 ruling 25). *"Build order"* was an agent's coinage from a passing phrase in ruling 165, withdrawn.
- **Control**, code and model-oriented (*ruled*, the census and MEL decisions of the contractor-kit run).

## What each row would produce

1. **Packages and orders (propose only).** The dock-trial repair package, one order:
   - its freeze declares every control altered during the drydock, each pair rerun mechanically;
   - the QAI inspects only the pairs of controls changed after their package was accepted, and those of the packages closed before the method (RP-2, RP-3, RP-9);
   - it carries every final inspection still lacking;
   - it closes on its own final inspection and your Gate 5.
   You initiate it at the drydock's close. Every other control is accepted by its own package's return to service (staging, ruled in review: *"C"*).
2. **GHI.** GHI #1421: retired and untaken terms still live across canon, the safe-mode prompt first. The inspection defects themselves land under row 4.
3. **Chore.** None. The method runs once per drydock.
4. **Canon amendments, on your go.**
   - **RP-12's page:**
     - each control's pair inspected by the QAI at restoration, at the latest by its package's return to service; the dock trial moved to the drydock, run by the crew, as a mechanical rerun with the QAI on the remainder;
     - ruling 201 restated as the method;
     - the red-witness point defined as the pair;
     - O6 task 4's held question 2 answered;
     - O6 to O9 taking their final inspection by RP-12's return to service, and O1 to O5 noting it;
     - the Accepted cells reconciled;
     - ruling 165's wording corrected by a dated note;
     - the retired *tranche* replaced by *repair order* across the contract (124 uses) and RP-12's page (5 uses).
   - **RP-12 O8's term witness** widened to all of canon, put as a ruling at O8's opening.
   - **The doctrine's § Seaworthy and the contract's exit conditions:** the dock trial before the sea trial, its scope and runner, and sea-trial deficiencies as blocking lines.
5. **Build, route for you to select.**
   - the enumerator of altered controls (git against a control registry, RP-13's MEL if it is first);
   - the pair runner, built on `gz arb red --commit`'s hunk reversion, and its receipt shape;
   - the declared control's point id in O6 task 4.
   Route ruled in review: the pair runner and the point to O6 task 4, the enumerator to RP-13.
6. **No action.**
   - Mutation sweeps are not part of the method.
   - The earlier trial inspections stand as evidence of their orders and are not redone.
7. **Further research.** Two follow-on runs: *the glossary's home*, where a ruled term and its rejected synonyms live so a witness can read them; and *inspection at civil rule*, how a control built outside a drydock reaches accepted when no dock trial follows.

## The costs, in the open

- **The QAI reviews are many, but spread.** Since 2026-10-20, 755 source files have changed, the census counts at least 421 code controls, and the model-oriented surfaces come on top of those. Each package carries its own controls' reviews at its return to service; the dock trial reruns the pairs mechanically and reviews only the remainder.
- **Only the model-oriented surfaces wait on RP-13,** each for its own self-test; a code control waits on nothing.
- **Five Gate 5s (O1 to O5) were given before their final inspection.** Their final inspection now confirms them rather than preceding them.
- **A red shows at its own package's return to service,** not at exit, which narrows the risk ruling 201 accepted. The packages closed before the method (RP-2, RP-3, RP-9) still carry theirs to the dock trial.
