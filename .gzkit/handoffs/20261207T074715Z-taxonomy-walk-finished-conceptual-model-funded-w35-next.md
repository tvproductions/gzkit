---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-07T07:47:15Z'
agent: claude-code
session_id: 042fd2b6-3795-4287-8c94-f0e053ef3b43
continues_from: .gzkit/handoffs/20261206T182224Z-burn-down-sealed-conceptual-model-to-signoff.md
---

## The Picture

### Tactical

The taxonomy walk is finished and the conceptual-model R&D is funded. Next is drafting W35's contract amendment from the walk, in a fresh session, for the operator to ratify.

### Operational

Finding 5 governs the order: the conceptual-model run and the walk are done; W35's amendment is next, then the identifier kinds, minting every unit and RP-14's baseline. 73 of 79 contract lines block return to service, and the seal holds. The lineage read surfaced placed work with no contract line, carried in Pending Work for the operator to route.

### Strategic

The road to 1.0 still waits behind the drydock (campaign at 7 of 30 items). What changed: the work vocabulary is settled end to end, the pool is redefined as draft feature packages, and the Release Package has its GZ- identity, so the amendment can make the walk canon.

## Current State Summary

This session resumed on the burn-down handoff, read the whole 96-handoff lineage, signed off the conceptual-model R&D and finished the drydock taxonomy walk.

- Lineage read: five read-only readers covered all 96 predecessors back to 2026-11-08; the findings were presented to the operator and the ones not ruled are carried under Pending Work.
- Conceptual-model R&D: review rows 2 and 4 corrected before sign-off (516b963eb); reviewed with the operator part by part; three decisions taken at review; funded (1450ea495). No row is executed by the sign-off.
- Taxonomy walk: T31 to T36 and T39 ruled as W52 to W79, with W56, W57 and W71 amended in session; T30 and T37 rows brought to the conceptual-model settlement. Every T row now reads ruled or settled.
- GHI #1435 filed: the pool converts into draft feature packages after return to service (W76).
- Synced: 40 commits pushed, origin/main at ea8da34a6; CI was queued on it at handoff.

## Important Context

- The walk's rulings are recorded in docs/governance/drydock-taxonomy.md section 9 (W52 to W79); every "corrected on T10's route (W35)" in them is owed by W35's amendment, the next step.
- W35 (2026-11-23, operator "A"): one contract amendment, the operator's act, adopting the walk's rulings as canon and correcting the contract's text, plus a revision (W27's rung) on each owning package (RP-2, RP-4, RP-6, RP-11, RP-12, RP-14), each U-correction assigned to the package owning its text.
- The amendment must be drafted against the whole contract (docs/governance/harbor-pilotage-candidate-2026-10-15.md), W1 to W79, U1 to U15 and the package specifications, read whole; this session stopped before it to give it a fresh context.
- Key rulings of this session: bare level, run and block never written alone; package always qualified, Python's own terms never renamed; bare repair is the kind of work, qualified as repair x or x repair; chores are their own repeating maintenance outside W10; freeze means lock-down only, the set-aside sense written kept as legacy; latitude for natural language (proceed to dispatch unchanged); a pool entry is a feature package in draft status (FP-nnnn-slug from the start, out of draft when every outcome is admitted, a real decision also a proposed ADR, converted under #1435 after return to service); the ADR id is ADR-nnnn-slug under W17, H5's editions standing; the Release Package is GZ-maj.min.patch-slug and RP- is the repair package's alone; a line repair order closes on the independent reviewer, not Gate 5; legacy ADR and OBPI states reconciled once as RP-14's migration map.
- The seal of 2026-12-06 holds: until exit no R&D run, change order or widening ruling except to repair a blocking finding.
- Ask one question at a time, put the operator's own model before options, check a replacement name against its owning standard and gzkit's vocabulary, and check later rulings before calling a row settled (insights of 2026-12-06).

## Decisions Made

- [operator-ruled] Proceed on the burn-down handoff after the full lineage read (verbatim: "proceed").
- [operator-ruled] Review the conceptual-model account in session (verbatim: "review it here with me").
- [operator-ruled] Movement D's package cites the hexagonal ledger rulings when proposed (verbatim: "cite them when Movement D is proposed").
- [operator-ruled] The relation of ruling to decision is put with the decision event's name (verbatim: "when Movement D's name is proposed").
- [operator-ruled] Rows 4, 5 and 7's placement is put at each row's go (verbatim: "yes").
- [operator-ruled] The conceptual-model R&D is funded (verbatim: "fund").
- [operator-ruled] T31's overloaded words are put one at a time (verbatim: "take each word").
- [operator-ruled] W53: level is never written bare (verbatim: "b").
- [operator-ruled] W54: the noun run is never written bare (verbatim: "b").
- [operator-ruled] W55: the noun block is never written bare (verbatim: "b").
- [operator-ruled] W56: package always qualified; Python's own terms are not renamed (verbatim: "c", then "we won't rename anything that is canonical to" / "Python").
- [operator-ruled] W57: bare repair is the kind of work; the FIX rename applies W6 (verbatim: "c", then "repair x, x repair? we are either repairing a thing or doing a kind of repair action.").
- [operator-ruled] W57: chores stand outside W10's repair discipline (verbatim: "chores are their own kind of repeating maintenance.").
- [operator-ruled] W58: freeze means lock-down, always qualified (verbatim: "c (we don't want to fully block natural language use here)").
- [operator-ruled] W59: proceed unchanged, with latitude for natural language (verbatim: "a (we are getting pedantic here, we need some latitude for natural language use).").
- [operator-ruled] W60 to W69: pause, hold, departure, terminate, advisory, clearance, gate, sortie, checkpoint and dispatch unchanged (verbatim, each: "no change").
- [operator-ruled] W70: interim forward notes for superseded rulings until Movement D (verbatim: "A").
- [operator-ruled] W71: a pool entry is a feature package in draft status (verbatim: "yes to this"; earlier "the old pool was a mistaken use of adrs, now a pool is a feature pack in draft status").
- [operator-ruled] W71 corrected: the ADR id follows W17 (verbatim: "A").
- [operator-ruled] W72: later rulings govern the feature package against no separate document (verbatim: "later rulings are correct (evolution of design)").
- [operator-ruled] W73: one record kind, FP-nnnn-slug from the start (verbatim: "A").
- [operator-ruled] W74: a feature package leaves draft when every outcome is admitted (verbatim: "B").
- [operator-ruled] W75: a pool entry's real decision becomes a proposed ADR (verbatim: "A").
- [operator-ruled] W76: the pool converts as one program after return to service (verbatim: "change to B").
- [operator-ruled] W77: legacy vocabularies reconciled as RP-14's migration map (verbatim: "yes, C as RP-14's migration map").
- [operator-ruled] W78: the Release Package is GZ-maj.min.patch-slug (verbatim: "A").
- [operator-ruled] W79: a line repair order closes on the independent reviewer (verbatim: "A").
- [operator-ruled] Git-sync before W35, then a fresh handoff with W35 left to a new session (verbatim: "yes").
- [agent-chose] Corrected review.md and the record's disposition rows 2 and 4 before sign-off (#1398 withdrawn; scorecard row 33c).
- [agent-chose] Filed #1435 through ghi-author and cross-linked #1429; recorded three improvement insights; brought T30 and T37 to the conceptual-model settlement.

## Immediate Next Steps

1. Present this handoff and book the operator's ruling with gz handoff decide.
2. Review the status board with the operator, as the settled rulings require at each resume (gz handoff rulings --search board).
3. Draft W35's contract amendment: read the contract, W1 to W79, U1 to U15 and the six package specifications whole; one amendment adopting the walk's rulings as canon, with a revision on each owning package and every correction assigned to its owner; put it to the operator to ratify.
4. Then the identifier kinds (W34; ADR identity's owner, RP-2 against H2's RP-6, put at its opening; #1302, #1303, #1351), minting every unit (finding 5), and RP-14's baseline seeded (finding 6).
5. Renew the MX lease on the operator's word through gz-mx if work resumes after 2026-12-07T15:15Z.

## Pending Work / Open Loops

- 73 contract lines block return to service; 6 transfer at the handback.
- Conceptual-model rows 1, 4, 5 and 7 each await the operator's go; rows 4 and 5 sit in no drydock order (ruling C) and row 7 is W15 against the seal, each put at its go.
- #1435, the pool conversion, is civil rule after return to service.
- From the lineage read, presented and not yet ruled or tracked: the house-style and hexagonal-specification R&D rows left out of ruling C's disposal; RP-7 change order items 1 to 3 and the house-style scaffold corrections with no contract line; the check-outcome R&D's RP-13 change order never issued (#1341 to #1343); the inspection-at-civil-rule run scheduled before the sea trial against the seal; two full-strength errors under #1189 with no owning order; RP-7 grades still marked proposed; RP-14 line 1822's stale gz wp surface text.
- Defects from the lineage read with no GHI: GhUnansweredError subclasses OSError (reference_checker.py:73); the pre-commit comment against mx/alarms.py:35; sync_surfaces.py:155-160 writing retired size limits; the constitutional invariant schema's classification field absent from its model; gz chores audit exiting 0 on missing logs; two ghi-close changes proposed 2026-12-03 and unapplied.
- 13 guard canaries await operator review; about 216 prunable worktrees and two stale subagent worktrees; the tautological-test debt was reported near its ceiling around 2026-12-13 (unverified).
- Commit 10a7f5f99 carries the operator's real name as git author; rewriting history is the operator's call.

## Verification Checklist

- uv run gz handoff resume: the position reads 73 blocking, 79 open.
- gh run list --limit 3: CI on ea8da34a6 or later reads success.
- git status --short: clean; git rev-list --left-right --count origin/main...HEAD reads 0 0.
- grep the drydock taxonomy's T rows: every row T1 to T40 reads ruled, settled or done.
- uv run gz validate --documents: passes.

## Evidence / Artifacts

- `docs/governance/drydock-taxonomy.md`
- `docs/rnd/conceptual-model.md`
- `docs/rnd/conceptual-model/review.md`
- `docs/governance/harbor-pilotage-candidate-2026-10-15.md`
- `.gzkit/insights/agent-insights.jsonl`

## Shift Turnover

Composed from the ledger as it stood at 2026-12-07T07:47:15+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

2980 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
