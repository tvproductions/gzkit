---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-11-30T10:54:41Z'
agent: claude-code
session_id: 4807d8a8-9962-4bd5-a9b5-027e6789f3fc
continues_from: .gzkit/handoffs/20261130T105124Z-rp12-o6-task4-opened-inspection-method-funded-schedule-next.md
---

## The Picture

### Tactical

RP-12 O6 task 4 (the final inspection and the red witness) is open, its build not started. Its two held questions are answered: RP-12 ruling 266 (a restored control is a cleared tag on a validator, check or hook surface, plus any control the order's freeze declares; c0b413869), and the second sent to R&D at the operator's word. The inspection-method R&D run is funded ("fund") and its rows carried out: RP-12 ruling 267 (b52be36db), the contract's § Rulings of 2026-11-30 and item 10 with the doctrine's § Seaworthy (201b27e30), RP-13 ruling 12 (2b31594a9), GHI #1421 for the retired-term residue. The operator then flagged "ruling" itself as an LLM-ism and informalism, and asked for everything booked here to be scheduled into the drydock. The operator then required that "ruling", kept or replaced, gets one glossary-level definition used consistently (on GHI #1421). All pushed (d41b9a211). Next: put that schedule to the operator, item by item.

### Operational

Out of service since 2026-10-20; the contract's discrepancy counts and the order table are as `gz handoff resume` prints them. RP-12 stays the critical path: O1 to O5 closed, O6 at task 4 of 5. The session added work that is booked but not scheduled: task 4's build grew by the pair runner and the declared control; O1 to O9 each owe a final inspection by RP-12's return to service; the drydock now ends with one dock trial run by the crew, booked as its own repair package, before the sea trial; RP-13's F4 enumerator lists controls altered since a commit; O8's term witness widens to all of canon; GHI #1421's residue sweep; two follow-on R&D runs (the glossary's home, inspection at civil rule). All pushed at d41b9a211; CI was green on d760b29fa (check on ubuntu and windows, coverage floor) and has not been read on the new head. The dependency-currency chore and GHI #1420 are still to offer.

### Strategic

The road to 1.0 is unchanged: the campaign plan, 7 of 30 items done, parked behind the drydock, whose exit is the strategic act. What moved is the exit's shape: item 10 now reads the dock trial, then the sea trial, and every control altered in the drydock, code and model-oriented, is accepted only on an inspected red-green pair. The project's lexicon is now an open strategic question: retired terms persist (GHI #1421), "ruling" is flagged as an informalism, and the glossary's home and a controlled-language standard (ASD-STE100, the pool ADR controlled-language-for-control-surfaces) are not yet decided.

## Current State Summary

Resumed 20261130T084724Z on the operator's "proceed as described" (booked with gz handoff decide). Board: picture and facts re-read; the next moves rewritten at the operator's word ("next moves need more elaboration and explanation", then "How about a few sentences followed by a list?"), the page's index.html changed to draw a next_points list (a JSON-text parse fix, then list markers restored); check passed. CI on d760b29fa: check ubuntu and windows and coverage-floor green; full-strength-report red by design. Opened RP-12 O6 task 4: held question 1 decided as RP-12 ruling 266 (c0b413869). Held question 2 opened a wider gap ("we don't seem to have a consistent policy/method"); the operator chose an R&D session. The inspection-method run (`docs/rnd/inspection-method.md`) ruled one method over four units (control, repair order, repair package, drydock), was reviewed with the operator outcome by outcome, signed off "fund", and its rows carried out: RP-12 ruling 267 (b52be36db), the contract and doctrine (201b27e30, mx_contract_amended booked by the hook), RP-13 ruling 12 (2b31594a9), GHI #1421. Through the review the operator corrected the agent's terms three times (build order, tranche and act, model surfaces left out of the trial) and then flagged "ruling" itself. All of it is pushed: git-sync landed d41b9a211 (main level with origin). After the predecessor handoff was written the operator required a glossary-level definition for "ruling" ("even with "ruling," it needs glossary-level definition so use is defined and consistent"), commented on GHI #1421; this handoff refreshes the predecessor to carry it.

## Important Context

Drydock open; every act is one commit with its Task: trailer; this session's trailer was TASK-rp12-o6-task4-final-inspection-red-witness, which task 4's build keeps. Shift turnover read this session: gz wp tag show --all printed 'No tag has been issued.'; gz wp runs printed 'No work package is in flight.'; gz obpi lock list shows the mx-session lock ACTIVE (renewed about 07:50 UTC for 24 hours). Terms: use only the ruled strata terms (repair package, repair order, task) and RP-12 by its id; never tranche, act, build order, page order, the kit, availability or restorer (GHI #1421 carries the residue). The operator flagged "ruling" as an LLM-ism and informalism ("The STE would have something to say about this"); no replacement term is decided, so do not coin one; numbered identifiers and the handoff tool's [operator-ruled] marker still use it. The status board (https://claude.ai/artifact/7qER9po2RYys2iQdsFwkHJ) is a Dashboard artifact written through ArtifactData: datasets point at uploaded JSON blobs; a file dataset hands a nested list to the page as JSON text; picture rows carry next (lead sentences) and next_points (a list). The R&D skill's rule bit twice: read canon's side before putting a question (the census and MEL decisions already made skills, rules and personas controls). Row 3 of the run was accepted on an unread fact: RP-13 ruling 9 already admitted the self-test chore; a wording correction is proposed, not made.

## Decisions Made

- [operator-ruled] "Ruling", kept or replaced, needs one glossary-level definition so its use is defined and consistent (verbatim: "even with "ruling," it needs glossary-level definition so use is defined and consistent").
- [operator-ruled] Git-sync this session's work (verbatim: "yes").
- [operator-ruled] Refresh the handoff and git-sync again (verbatim: "freshen up the handoff and git sync again.").
- [agent-chose] The glossary-definition requirement recorded on GHI #1421 as its acceptance for "ruling", the word itself not excluded.

## Immediate Next Steps

1. Present the computed position and this picture, rewrite the board's picture dataset (lead sentences and a next_points list for each level) from the verified picture, and review the board with the operator.
2. Put the schedule to the operator, one item at a time, as the operator asked ("the work needs to be scheduled into the dry dock"): for each booked item in Pending Work, which repair package and repair order carries it, and in what order, beginning with RP-12 O6 task 4's grown build.
3. Schedule the glossary's-home R&D run (row 7), which owes "ruling" a glossary-level definition used consistently, kept or replaced (operator, on GHI #1421), read against ASD-STE100 Issue 9 and ADR-pool.controlled-language-for-control-surfaces; coin no replacement term before it.
4. Read CI on d41b9a211 (gh run list --branch main --limit 3); then offer the dependency-currency chore and GHI #1420, each as its own act.

## Pending Work / Open Loops

Booked, not scheduled (each to be placed into the drydock by the operator). (a) RP-12 O6 task 4's build: the red-witness point and the final-inspection point on the order record; the pair runner on gz arb red --commit's hunk reversion with its receipts; the declared control and its point id (held by ruling 266); RP-12 ruling 267. (b) O6 task 5, O6's close and Gate 5, its final inspection owed by RP-12's return to service; then O7 to O9. (c) O1 to O9's final inspections, by RP-12's return to service (ruling 267). (d) RP-12 O8's term witness widened from RP-12's personas and skill to all of canon, put as a decision at O8's opening (inspection-method row 4). (e) RP-13 ruling 12: F4's enumerator also lists controls altered since a named commit. (f) The dock-trial repair package (row 1): the operator initiates it at the drydock's close, after every repair package, RP-13 included; it reruns every pair and carries the remaining final inspections. (g) GHI #1421, the retired-term residue across canon, the safe-mode prompt first (.claude/hooks/mx-awareness.py says "every act" and "punch list"); "ruling" added as an operator-flagged candidate. (h) Two follow-on R&D runs with their go (row 7): the glossary's home, and inspection at civil rule. (i) The "ruling" term: it needs one glossary-level definition, used consistently, whether kept or replaced (operator, GHI #1421 comment of 2026-11-30); the glossary's-home run settles where it lives. (j) Proposed, not made: row 3's reason in docs/rnd/inspection-method.md to say the self-test chore was admitted by RP-13 ruling 9 and re-runs self-tests, not pairs. Carried from earlier: the dependency-currency chore (the scheduled job red on coverage 7.17.5 to 7.18.0 and ty 0.0.112 to 0.0.114) and GHI #1420, not offered; two functions over the lizard block band (insight 2026-11-29T22:02Z); c49fdfa58 closed task 3 without its own independent review; the mkdocs INFO about governance/arb-middleware.md's anchor #attestation--worked-example, untracked; nine guard canaries await review; 38 chores overdue.

## Verification Checklist

uv run gz handoff resume; git log --oneline 079d7ebfe..HEAD (this session's commits, pushed through d41b9a211); git rev-list --left-right --count origin/main...HEAD (0 0 at writing); uv run gz validate --documents; uv run gz validate --cli-alignment; gh issue view 1421 --json state,comments; uv run gz obpi lock list; uv run gz wp tag show --all; uv run gz wp runs; gh run list --branch main --limit 3; grep -n "^267\. " docs/governance/harbor-ro12-contractor-kit.md; grep -n "Rulings of 2026-11-30" docs/governance/harbor-pilotage-candidate-2026-10-15.md; grep -c '"mx_contract_amended"' .gzkit/ledger.jsonl.

## Evidence / Artifacts

The R&D record `docs/rnd/inspection-method.md` and its review `docs/rnd/inspection-method/review.md`; RP-12 rulings 266 and 267 and the coupled amendments in `docs/governance/harbor-ro12-contractor-kit.md`; the contract's § Rulings of 2026-11-30 and exit item 10 in `docs/governance/harbor-pilotage-candidate-2026-10-15.md`; § Seaworthy in `docs/governance/safe-mode-doctrine.md`; RP-13 ruling 12 in `docs/governance/harbor-ro13-mode-contract.md`; the safe-mode prompt text in `.claude/hooks/mx-awareness.py`; the STE source entry `docs/governance/research_sources/asd-ste100-issue-9.md` and the pool ADR `docs/design/adr/pool/ADR-pool.controlled-language-for-control-surfaces.md`; this session's insights in `.gzkit/insights/agent-insights.jsonl`. GHI #1421 and its comment of 2026-11-30.

## Settled Rulings

2795 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
