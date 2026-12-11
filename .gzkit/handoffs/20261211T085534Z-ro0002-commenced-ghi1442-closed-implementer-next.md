---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-11T08:55:34Z'
agent: claude-code
session_id: 46a36562-426e-4461-937e-60d0d98fe3b7
continues_from: .gzkit/handoffs/20261211T004821Z-rts0001-bounded-hierarchy-rp0012-order-opened.md
---

## The Picture

### Tactical

Now: RO-0002-landed-work-close is commenced on RP-0012, frozen on two REQs that passed the independent nine-criteria review; #1442 is fixed and closed; #1443 to #1449 are filed. No code for #1441 is written. Next, on the operator's ruling: dispatch the Implementer under RO-0002 and build its twelve criteria test-first.

### Operational

51 days out of service; 109 of 115 open contract lines block. The work now runs on the hierarchy: the catalog holds its first two order records (RO-0001 terminated, RO-0002 commenced) and ten repair REQs, and RP-0002, RP-0003 and RP-0012 carry their problems as GHIs. RO-0002 builds the landed-work close, which RP-0003's pilot needs; RP-0003 now also carries #1443 and #1448, which resolve before it closes. The receipted-review loop took six rounds to pass one REQ pair: REQ authoring is where orders now spend their time.

### Strategic

Did not move: 1.0 is gzkit governing agent work through ruled records rather than prose; the campaign stands at 7 of 30 items, parked behind the drydock since 2026-10-20 (as 20261211T004821Z described). Progress is counted in closed orders against RTS-0001's fixed bound, and this session ran the first order through review, freeze and commencement.

## Current State Summary

The operator resumed from 20261211T004821Z and ruled each step in turn. This session:
(1) republished the drydock board;
(2) fixed GHI #1442 directly under the GHI: stage() now requires the held-package baseline (1632337c0), with tests aa00a4e21 and fb5d8b9b9 covering REQ-0002-held-baseline-on-change; an independent spec-reviewer confirmed it on the issue, it was closed with evidence, and the close was recorded against RP-0012;
(3) recorded the footprint change order on RP-0012 for three of the four ruled paths (82a8b67fb);
(4) traced the five pre-existing full-suite failures, filed them as six GHIs (#1443 to #1448) and attached them to RP-0002 and RP-0003 (54fb579f5);
(5) opened RO-0001-landed-work-close, the catalog's first order record; REQ-0001 then failed the receipted BABOK review, and after the operator's rulings and five more review rounds REQ-0010-landed-close-on-final-point and REQ-0006-landed-close-credit-two pass all nine;
(6) terminated RO-0001 at Gate 5 on the operator's words and opened RO-0002-landed-work-close, froze it on REQ-0010@1 and REQ-0006@1, and commenced it with no isolation;
(7) filed GHI #1449 (nested claude --print reviewer sessions write repo handoffs).
No implementation code for #1441 is written yet. Main is in sync with origin.

## Important Context

The hierarchy stands as ruled: epic RTS, story RP, order RO closing through Gate 5, action TASK (requirements-model § 13.1). Speak only in these terms.
The drydock board (https://claude.ai/artifact/7qER9po2RYys2iQdsFwkHJ) is re-read from the record and republished at every resume.
A repair REQ is written only by gz wp req new, and there is no edit verb, so each revision supersedes the last. The REQ chain for #1441 is REQ-0001 to REQ-0010; only REQ-0010 and REQ-0006 are baselined.
No order verb amends an order's record.
Attaching an issue to a held package needs that package's row removed from data/held_package_issue_baseline.json first, one package per attach; removing two rows at once leaves the second unlisted and issueless, and the attach is refused.
Receipted reviews run as: uv run gz arb step --name specreview --max-output-chars -1 -- claude --agent spec-reviewer --model opus --print "Read <brief> and perform that review." < /dev/null. Each run writes a session-exit bookmark into .gzkit/handoffs/ (GHI #1449). Write the brief with a heredoc and check it before the run: a failed sed once produced a malformed brief (receipt 10692d4c).
The full unit suite's five failures predate this session (identical at 0cd3870b1) and are tracked as #1443 to #1448.
#1447 makes the pre-push guard fail in any repository lacking gzkit's requirements model.

## Decisions Made

- [operator-ruled] Fix GHI #1442 as a direct fix under the GHI (verbatim: "A").
- [operator-ruled] Write a repair REQ for #1442 so its tests carry @covers (verbatim: "A").
- [operator-ruled] Record the footprint change order with the three existing paths now; tests/test_order_ledger_landed.py joins by a second change order once it exists (verbatim: "A").
- [operator-ruled] Push, then have a reviewer subagent confirm #1442 and close it (verbatim: "A").
- [operator-ruled] File each pre-existing failure as a GHI through ghi-author and attach it to the repair package whose surface it sits in (verbatim: "A").
- [operator-ruled] Open the order for the landed-work close under RP-0012 (verbatim: "A").
- [operator-ruled] Review the REQ with a receipted spec-reviewer before freeze, then freeze and commence if it passes (verbatim: "A").
- [operator-ruled] An order closed on landed commits owes a final inspection before its Gate 5 (verbatim: "A").
- [operator-ruled] Every landed close names at least one repair REQ@revision, and the inspector reads the commits against it (verbatim: "b").
- [operator-ruled] The inspection is the landed order's own final point before its Gate 5, reversing ruling 273 for the landed path; ruling 267's dock trial still follows (verbatim: "A1").
- [operator-ruled] Replace RO-0001, whose record named the superseded REQ-0001, by terminating it and opening a new order (verbatim: "a").
- [operator-ruled] Terminate RO-0001 at Gate 5 and open RO-0002 (verbatim: "terminate it and open RO-0002").
- [operator-ruled] Freeze RO-0002 on REQ-0010@1 and REQ-0006@1 with the drafted risk note, then commence it (verbatim: "A").
- [operator-ruled] Write the handoff now, filing the bookmark finding and republishing the board first (verbatim: "A").
- [agent-chose] Made stage()'s baseline a required argument, the class fix, rather than passing it at the two call sites alone.
- [agent-chose] Split the guard-canary failure into two GHIs (#1446, #1448): two causes in two packages, and an issue is held by one package only.
- [agent-chose] Attached #1443 and #1448 to RP-0003 and #1444 to #1447 to RP-0002 by footprint and origin.
- [agent-chose] Dropped REQ-0003's footprint tie for landed commits after the review found it shut out RP-0009 (empty footprint); the order's own final point ties the commits to the REQ instead.
- [agent-chose] Refused a freeze once a landed final point is recorded, and required each landed commit's committer time to precede the order's opening.
- [agent-chose] Commenced RO-0002 with --no-isolation: it takes no guard out of service.

## Immediate Next Steps

1. Re-read the drydock board's facts from the record, republish it, and review it with the operator.
2. Book the Implementer dispatch under RO-0002-landed-work-close and build REQ-0010-landed-close-on-final-point's eight criteria and REQ-0006-landed-close-credit-two's four test-first in tests/test_order_ledger_landed.py, on the operator's ruling.
3. Once that file exists, record the second change order adding tests/test_order_ledger_landed.py to RP-0012's footprint with the words already given.
4. Run RO-0002's acceptance (init, prove with a mutation spec, independent review through an ARB receipt, human review), its own final inspection, accept, and close through Gate 5 on the operator's words.
5. Then pilot the landed close on RP-0003's four landed orders: each needs a GHI and a repair REQ written after the fact (ruling "b"), and RP-0003's #1443 and #1448 must resolve first.

## Pending Work / Open Loops

- GHI #1449 (nested reviewer sessions write repo handoffs) is unattached to any package; the seven bookmarks it names are committed (d4316d580) and await gz handoff archive under its fix.
- The 2026-12-11 review's minor notes for RO-0002's tests: a refuted point whose stop was lifted, "recorded" undefined in REQ-0010's Terms, criterion 5's evidence narrower than its outcome, --landed on a frozen or commenced order, a landed point recorded on an already-frozen order, and #1441's package-close acceptance item.
- GHIs #1443 to #1448 are open on RP-0002 and RP-0003; #1447 is the most serious (the pre-push guard fails outside gzkit's tree).
- Carried from earlier handoffs: GHI #1303's independent review and close; RP-0010 parked inside the bound and RP-0008's first three orders after the exit, both awaiting a ruling; the 115 open contract lines become GHIs on their packages or are struck by ruling, package by package.

## Verification Checklist

- uv run gz handoff resume
- uv run gz wp order show RO-0002-landed-work-close reads commenced on baseline REQ-0010-landed-close-on-final-point@1 and REQ-0006-landed-close-credit-two@1
- uv run gz wp show RP-0012-contractor-kit lists #1441 open and #1442 resolved
- uv run gz validate --catalog
- gh issue view 1442 --json state reads CLOSED; gh issue list --search "1443 OR 1449" shows #1443 to #1449 open
- uv run -m unittest tests.commands.test_wp passes
- git rev-list --left-right --count origin/main...HEAD reads 0 0

## Evidence / Artifacts

- `src/gzkit/work_package_store.py` and `src/gzkit/commands/wp.py` (the #1442 fix)
- `tests/commands/test_wp.py` (HeldBaselineOnChangeTests)
- `data/catalog/reqs.json` (REQ-0002 to REQ-0010)
- `data/catalog/orders.json` (RO-0001 terminated, RO-0002 commenced)
- `data/catalog/work_packages.json` (RP-0002, RP-0003 and RP-0012 issues and footprint)
- `data/held_package_issue_baseline.json` (RP-0002 and RP-0003 rows removed)
- `artifacts/receipts/arb-step-specreview-f0afbc57d3674c2cbec89bf8a48984b8.json` (the passing review)
- `artifacts/receipts/arb-step-specreview-8eb30e470d17486f82e973210dd23a86.json` (REQ-0001's failed review)
- `artifacts/receipts/arb-red-commit-1632337c0dd7-293b16bd1219400a94fb0bb22ca457a5.json`
- `artifacts/receipts/arb-step-unittest-9a359d8cd0ee4a12ba45e78584968516.json` (full suite, the five pre-existing failures)

## Shift Turnover

Composed from the ledger as it stood at 2026-12-11T08:55:34+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- `RO-0002-landed-work-close` (RP-0012-contractor-kit) commenced

## Settled Rulings

3093 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
