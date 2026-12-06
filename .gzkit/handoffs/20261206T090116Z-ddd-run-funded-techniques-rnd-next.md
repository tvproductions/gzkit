---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-06T09:01:16Z'
agent: claude-code
session_id: 7f296c4c-f972-466e-ac2d-be5483f57d9e
continues_from: .gzkit/handoffs/20261206T013053Z-rp12-o7-closed-gate5-attested-rnd-next.md
---

## The Picture

### Tactical

This session ran the glossary's-home R&D run, the DDD-discipline run, to sign-off: nine questions ruled, funded on the operator's "yes, do, fund, go", and row 4 landed and pushed. gz-rnd now puts each question open with the agent's options beside the operator's answer; RP-12 ruling 301 moves the crosswalk into one project glossary that O8 builds; the Magna Carta records the run. Next: the R&D run on the video's eleven debugging and design techniques, which the operator booked for after the glossary run.

### Operational

RP-12 stays the critical path: O7 done, the glossary run done; next the techniques R&D run, then O8 as ruling 301 widens it (the project glossary, its write verb and the term witness, with the four personas, gz-repair-pipeline and the surveillance dispatch) carrying GHI #1421, then a new fold-in repair order before O9, O9, the final inspections, the dock trial and the sea trial. 46 days out of service, 17 of 70 contract lines blocking. Full-strength findings unchanged at 578: 576 hexagon_tests and 2 sensitivity-floor (GHI #1189).

### Strategic

The road to 1.0 is unchanged: the campaign plan, 7 of 30 items done, parked behind the drydock. What moved: DDD's language arm, declared foundational beside TDD and BDD but never built, now has a funded design. One project glossary, data/glossary.json with a generated root GLOSSARY.md; each entry carries its standing, rejected synonyms and retired names; written only through a gz verb; checked by the term witness; shipped to adopters beside their own. ADR-pool.ddd-domain-cascade is superseded, not promoted.

## Current State Summary

Resumed 20261206T013053Z (operator: "yes"). Step 1: CI on 0ef950dfb green on ubuntu and coverage-floor; the full-strength report's 578 is 576 hexagon_tests, matching a local run, plus 2 sensitivity-floor findings carried from the prior run (GHI #1189). Step 2: the DDD-discipline R&D run opened, worked through Q1 to Q9 and the seven dispositions, reviewed and funded. Row 4 carried out after the sign-off in three commits; the run's record in a fourth; all four pushed (58ed4ab42..bc8594f22), pre-push gz check passing. Earlier the operator pasted a YouTube transcript (Thom Code, 'Programming Skills Smart Programmers Use That Average Programmers Never Heard Of', 2026-12-02, eleven techniques) and ruled that its R&D run opens after the glossary run; that is the next work.

## Important Context

The techniques run's material is NOT in the repository: the transcript and the video description were pasted in session and kept out of this public repo as third-party content (the description also carries a third-party contact email). Re-obtain it from the operator or work from the primary sources the description names: Gauss CACM 25(11) 1982; git-bisect and git-log -S docs; Zeller and Hildebrandt IEEE TSE 2002; Feathers 2004; Ellnestam and Brolund 2014; Hughes FMCAD 2011 and Hypothesis; Knuth 1974; Gregg's flame graphs; Dean and Norvig's latency numbers; King 2019, Parse, don't validate. The agent's first mapping, given in chat before the run and unread against any source, is hypotheses only: Chesterton's fence plus the pickaxe as a witness that the airlock cites why a guard exists before it is removed (src/gzkit/red_witness.py already mentions log -S, unread); property-based tests over the corpus compose/playback round trip, semantic ID ordering, ledger replay and frontmatter round trips, with Hypothesis a third-party dependency under STDLIB-FIRST; git bisect run and delta debugging as a minimal-repro step for GHIs; Mikado for drydock prerequisite trees; characterization tests in tension with AGENTS.md DO IT RIGHT #6 and the tautological-debt ceiling. Put the run's questions open, operator's answer first (gz-rnd 0.10.0, Interrogate). The operator also said safe mode is carrying more ceremony than normal operations: where doctrine leaves a mechanical choice open, take the precedent and proceed.

## Decisions Made

- [operator-ruled] Open the techniques R&D run after the glossary run (verbatim: "open the gz-rnd session after the glossary run").
- [operator-ruled] Start the glossary's-home run now, after reading CI (verbatim: "yes").
- [operator-ruled] DDD run Q1, one project glossary (by selection: "A: One glossary (Rec.)"; confirmed verbatim: "A stands").
- [operator-ruled] DDD run Q2, entries carry standing, rejected synonyms and retired names (by selection: "A: Standing model (Rec.)").
- [operator-ruled] DDD run Q3, entries written only through a gz verb that books their evidence (by selection: "A: Through a gz verb (Rec.)").
- [operator-ruled] The run's frontier confirmed (verbatim: "those are the right questions, proceed").
- [operator-ruled] DDD run Q4, authority data/glossary.json, view the root GLOSSARY.md (by selection: "A: data/ + root view (Rec.)").
- [operator-ruled] DDD run Q5, held terms fold in by standing, conflicts put to the operator (by selection: "A: By standing (Rec.)").
- [operator-ruled] DDD run Q6, adopters get gzkit's glossary read-only beside their own (by selection: "A: Two layers (Rec.)").
- [operator-ruled] DDD run Q7, ADR-pool.ddd-domain-cascade superseded and kept (by selection: "A: Supersede, keep (Rec.)").
- [operator-ruled] DDD run Q8, ruling kept with one defined sense (by selection: "A: Keep, define (Rec.)").
- [operator-ruled] DDD run Q9, the cause left unruled (verbatim: "at this point, I a not sure. if we are serious about DDD, the this glossary is needed.").
- [operator-ruled] Row 1 admitted in full (verbatim: "1", then "then do all").
- [operator-ruled] Row 4 given its go, rows 2, 3, 5, 6 and 7 as drafted (verbatim: "do all, ALL").
- [operator-ruled] The DDD-discipline run signed off (verbatim: "yes, do, fund, go").
- [operator-ruled] Proceed on the commit trailer without further ceremony (verbatim: "do what makes senswe, safe mode is turning out to carry more ceremony than normal ops - just get on with it").
- [agent-chose] Carried the commits on Task: TASK-rp12-o7-task5, as the post-O7 handoff commit 58ed4ab42 did, no TASK being open between O7 and O8.
- [agent-chose] Made row 4's edits after the sign-off, as the inspection-method run's precedent ordered them.
- [agent-chose] Recorded the miss of putting Q1 to Q8 options-first in the run's record and as a defect insight, and fixed gz-rnd in row 4(a).

## Immediate Next Steps

1. Present this handoff and book the operator's ruling with gz handoff decide.
2. Open the techniques R&D run through the gz-rnd skill, as the operator ruled; get the transcript again from the operator or work from the primary sources Important Context names, and put each question open.
3. Read CI on the pushed head bc8594f22, the windows job included.
4. Then O8 under ruling 301 with GHI #1421, the fold-in repair order, O9, the final inspections, the dock trial and the sea trial; row 1(c) and 1(d) of the DDD run wait on the operator's opening.

## Pending Work / Open Loops

Row 1 of the DDD run is commissioned and unopened: (a) O8's widened scope, (b) the fold-in repair order between O8 and O9 (its identifier given when cut), (c) ADR-pool.ddd-domain-cascade marked Superseded with a superseded_by shape no pool ADR has used, (d) adopter delivery after return to service. Row 4(d) is carried by ruling 301 into O8. Two insights await the operator's review: the gz-rnd questioning defect (2026-12-06T03:29:10Z, fixed by 729d18e41) and the operator's safe-mode ceremony correction. Unread sources noted in the run: Khononov, cited by the hexagonal specification; Evans's Published Language and Shared Kernel patterns. The core term carries three senses and goes to the operator in the fold-in. Carried from earlier: tautological debt under its declining ceiling, the dependency-currency scan within its period, thirteen canaries awaiting review, and O7's carried items for the final inspection.

## Verification Checklist

gh run list --branch main --limit 1 (CI on bc8594f22). GZKIT_MX_FULL_STRENGTH=1 uv run gz validate (578: 576 hexagon_tests, 2 sensitivity-floor-violation). uv run gz validate --cli-alignment --documents (passes). grep -n '^301\. ' docs/governance/harbor-ro12-contractor-kit.md (ruling 301 present). uv run gz insights list or the insights file tail (two records of 2026-12-06).

## Evidence / Artifacts

`docs/rnd/ddd-discipline.md`, `docs/rnd/ddd-discipline/review.md`, `docs/rnd/ddd-discipline/sources/pocock-evans-primary-texts.md`, `docs/rnd/ddd-discipline/sources/rnd-term-inventory.md`, `.gzkit/skills/gz-rnd/SKILL.md`, `docs/governance/harbor-ro12-contractor-kit.md` (ruling 301), `docs/governance/build-to-1.0-campaign-2026-09-20.md` (amendment 2026-12-06). Commits f47349ed1, 729d18e41, 9942cf35a, bc8594f22.

## Shift Turnover

Composed from the ledger as it stood at 2026-12-06T09:01:16+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

2917 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
