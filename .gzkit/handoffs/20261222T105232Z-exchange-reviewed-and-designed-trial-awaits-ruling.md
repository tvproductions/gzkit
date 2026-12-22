---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-22T10:52:32Z'
agent: claude-code
session_id: 091c4e9c-1379-456c-af48-72facb99e468
continues_from: .gzkit/handoffs/20261222T100839Z-addendum-not-built-meaning-unsettled.md
---

## The Picture

### Tactical

The operator answered the last handoff with written direction, the first real play of the exchange it describes. This turn reviewed the addendum's outcome and seven requirements, traced the word "tranche", and designed the exchange. Nothing was admitted, superseded, built or frozen. Next: the operator rules on running the trial.

### Operational

RP-5 is still the front, stopped before any freeze. The recommended order is trial first, then a smaller outcome admitted from what the trial shows, then the rest of RP-5. In the way: a catalog requirement cannot be withdrawn until RP-5's withdrawal verb lands; RP-5's own remaining work has no repair order on record; the MX lease was reported to lapse about 2026-12-23T01:01Z, not re-verified.

### Strategic

The aim did not move: get the replacement taxonomy right and leave the drydock on sound evidence. What changed is the method for this feature. The operator asked that it be tried by hand first and its lasting governance settled after it is seen working. Last described in 20261222T100839Z-addendum-not-built-meaning-unsettled.md.

## Current State Summary

Session `091c4e9c-1379-456c-af48-72facb99e468`, resumed from `20261222T100839Z-addendum-not-built-meaning-unsettled.md`.

**The operator direction this turn played from.** "Operator addendum for the next GZKit turn", 4,143 characters, pasted into the resumed session. It is booked word for word as the `handoff_resume_decided` event of `2026-12-22T10:51:56.309864+00:00` in `.gzkit/ledger.jsonl`, against that handoff. It arrived in answer to the agent's question asking for one real use of an addendum.

**How it shaped the turn.** It replaced the handoff's step 1 (ask for an account of use) by supplying the account, limited the turn to review and design, and set three deliverables. All three were returned in the session: the review of `OUT-0001` and `REQ-0012` to `REQ-0018`, the trace of "tranche", and a design for the exchange with a trial.

**State.** No requirement, design record, code, work package or order was changed. The only writes were the booked direction and this handoff, with the exit bookmark `20261222T103918Z-session-exit-bookmark.md` folded in; it held nothing live.

**Corrections to the last handoff.** `main` matched `origin/main` at the start of this session, so its commits are pushed, not local. `docs/governance/work-structure-draft.md` is committed (`3c48ae624`).

Verified: 120 catalog tests pass; `gz validate --catalog` passes; `tests.governance.test_guard_canaries` has its one known failure. The design was probed in a temporary project over the real handoff functions. Not run: the full unit tier, `gz check`, Behave.

## Important Context

**1. The seven requirements, read against the use the operator described.**

| Record | Fits | Recommendation |
|---|---|---|
| `REQ-0012` record direction | partly | Keep exact words and an untouched original. Drop the refusal on any other handoff; adding goes to the newest authored handoff unless one is named |
| `REQ-0013` show at resume | partly | Keep original and additions together, in order. Drop "advisory until confirmed" |
| `REQ-0014` session start | partly | Merge with `REQ-0013`. Name the additions and where to read them, after the steps, never above them and never in part |
| `REQ-0015` nothing added, nothing changes | yes | Keep |
| `REQ-0016` newest entry in effect | no | Replace: every addition stands, in the order given |
| `REQ-0017` changed text refuses `proceed` | no | Drop. Git shows no authored handoff modified since 2026-11-01 |
| `REQ-0018` recheck before booking | no | Drop the recheck; keep naming material discrepancies, as skill text |
| `OUT-0001` statement | no | It says the direction is advisory and the operator is asked to confirm it |

Missing from all seven: the next handoff naming the additions it was played from. The smallest set is four behaviors: add, read together, nothing added changes nothing, carry forward.

**2. How to retire them.** A REQ is superseded one for one, and `withdrawn` waits on RP-5, so `REQ-0017` and `REQ-0018` have no exit inside `OUT-0001`, and its statement cannot be edited. Recommended: move `OUT-0001` to `deferred` with `gz catalog transition`, on the operator's word, and admit a new small outcome after the trial.

**3. "Tranche".** The agent did not write it in the last turn's messages, commands or edits. It was in 14 tool outputs of session `0db921b6`. Candidates for what the operator saw: the file name `20261216T105425Z-step1-codes-landed-tranche-retired-capability-question-next.md` in the resume lineage; the § Tranches heading of `docs/governance/harbor-ro11-intake.md`, read at 09:44:01Z; lines 464 and 544 of the work structure draft. Which one cannot be established: nothing records what was on screen.
- Still operative: the `procedure` text of ten packages in `data/catalog/work_packages.json` defines their repair orders as a page's § Tranches; `docs/governance/harbor-contractor-brief.md` sequences work by it; 12 open contract lines name it, 3 of them blocking; `airlineops-parity-scan` uses it for a piece of work; several `gz` messages print it.
- No code branches on it. `gz validate --one-home-terms` refuses only a definition of it, not a use, and does not read JSON or `harbor-` pages.
- The real gap is under the word. RP-5's open sixth slice, the catalog verbs after entry, has no repair order; `RP-0005` reads not initiated. The contract's line that `orders.json` is empty is stale: it holds `RO-0001` to `RO-0003`. Package, order, FIX and task can express every case found, so no new unit is proposed.

**4. The design.** Each addition is one file, `.gzkit/handoffs/addenda/<handoff file stem>/01.md`, then `02.md`, holding only the operator's words. The folder name is the link, the number is the order, and the handoff file is never opened for writing. Probed: the words came back exact, including quotes, an ellipsis and to-do markers; the original stayed byte-identical; today's list, resume and session start ignored the folder; overwriting an addition was refused by exclusive creation; a successor validated with the additions as evidence. The operator's 4,143 characters exceed the 4,000-character session-start budget, so session start should name additions and resume should print them.

**5. The trial.** No code: the operator pastes an addition, or saves it as the next numbered file; the agent saves pasted words as that file before acting, plays from both, and names each addition in the next handoff.

## Decisions Made

- [operator-ruled] The scope of this turn (verbatim: "This turn is for review and design. Stop before any freeze. Bring me one consolidated return before admitting or superseding requirements, changing the design or implementation, or dispatching work.").
- [operator-ruled] What an addition is (verbatim: "If I issue an addendum, it extends the handoff for resumption. Each addition stays in the exchange in the order given. The next session reads the original and my additions together. My direction can change the next move.").
- [operator-ruled] Existing approvals stand (verbatim: "If a particular action requires separate authorization under GZKit’s existing rules, bring me that specific decision.").
- [operator-ruled] How the exchange is built (verbatim: "Develop and trial it alongside the current workflow so its own unfinished rules do not govern its construction. We can settle its lasting governance after seeing it work.").
- [operator-ruled] A new unit of work (verbatim: "If there is a real need those units cannot express, show me the concrete case and bring the design choice back to me before encoding it.").
- [agent-chose] The direction was booked through the existing `gz handoff decide` as `proceed`, with no step set aside, rather than started as the first trial file, because the trial itself awaits the operator's word.
- [agent-chose] Recommended a numbered file over a ledger event as the carrier: it needs no new event type, can be tried without code, and can be written by the operator directly. This departs from the operator's design preference of 2026-12-19 for the ledger event, so it is theirs to rule.

## Immediate Next Steps

1. Read any direction the operator adds to this handoff, together with it. Stop before any freeze.
2. If the operator approves the trial, run it by hand as § Important Context item 5 describes, across at least one plain resume, one addition, two additions, and one that redirects a recommendation. Record what worked and what did not.
3. Put the remaining decisions in § Pending Work to the operator one at a time.
4. After the trial, and only on the operator's word, admit the smaller outcome and correct `docs/design/briefs/SPEC-operator-addendum.md`; then build it, tests first.
5. Then return to the rest of RP-5: its remaining work named as repair orders, the work order run, and the catalog's edit and withdrawal verbs.

## Pending Work / Open Loops

Decisions the operator holds:
- Whether to run the trial with numbered files beside the handoff.
- Whether an issued addition is itself the go for its turn. The operator's words this turn say it changes the next move; the ruling of 2026-12-19 said it grants no standing authorization and is confirmed at resume. Recommended: it is the go, except where an existing rule needs a specific approval.
- Whether `OUT-0001` moves to `deferred` now, with a smaller outcome admitted after the trial.
- Whether the live uses of "tranche" are reworded now or with each package, and whether RP-5's remaining work is opened as a repair order before it is worked.

Other loops:
- `docs/governance/work-structure-draft.md` defines twelve terms that `gz validate --one-home-terms` holds to the requirements model alone. Advisory in the drydock; it would fail at exit. The draft needs links to § 13, a move, or a ruling.
- The contract line under RP-0 saying `data/catalog/orders.json` is empty is out of date.
- The proof check of `d5696c59d` does not exempt a superseded REQ.
- Three stale guard canaries await the operator's review: `requirements-catalog-orders`, `requirements-catalog-repair-reqs`, `requirements-catalog-work-packages`.
- The MX lease renewal is on the operator's word through gz-mx.
- This handoff's commit is local; pushing is the operator's call.

## Verification Checklist

- `uv run gz validate --catalog` passes; `data/catalog/` is unchanged since `23cb54254`.
- `uv run gz wp runs` reports nothing in flight.
- `uv run gz wp show RP-0005` reads not initiated.
- `uv run gz validate --one-home-terms` lists twelve advisory findings, all in the work structure draft.
- `git log --since=2026-11-01 --diff-filter=M --name-only -- .gzkit/handoffs/` names no authored handoff.
- `grep 2026-12-22T10:51:56.309864 .gzkit/ledger.jsonl` returns the operator's direction in full.

## Evidence / Artifacts

- `.gzkit/ledger.jsonl`
- `.gzkit/handoffs/20261222T100839Z-addendum-not-built-meaning-unsettled.md`
- `docs/design/briefs/SPEC-operator-addendum.md`
- `data/catalog/outcomes.json`, `data/catalog/reqs.json`, `data/catalog/work_packages.json`, `data/catalog/orders.json`
- `docs/governance/drydock-taxonomy.md`, `docs/governance/ieee/requirements-model.md`, `docs/governance/harbor-contractor-brief.md`
- `docs/governance/harbor-ro5-work-packages.md`, `docs/governance/harbor-ro11-intake.md`
- `src/gzkit/handoff_api.py`, `src/gzkit/session_start.py`, `src/gzkit/governance/trust_audits/one_home_terms.py`

## Shift Turnover

Composed from the ledger as it stood at 2026-12-22T10:52:32+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

3296 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
