---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-22T11:08:16Z'
agent: claude-code
session_id: 091c4e9c-1379-456c-af48-72facb99e468
continues_from: .gzkit/handoffs/20261222T105232Z-exchange-reviewed-and-designed-trial-awaits-ruling.md
---

## The Picture

### Tactical

The addendum is now understood from the operator's own account and a real use of it, but it is not built, and the trial the agent proposed was declined. Seven requirements were reviewed; most do not fit. No requirement, design or code changed. Next: read this with the operator, and any direction they add, before proposing anything further.

### Operational

RP-5 is still the front, stopped before any freeze. The addendum's requirements need replacing before any order can bind them, and a catalog requirement cannot be withdrawn until RP-5's withdrawal verb lands. RP-5's own remaining work has no repair order on record. The MX lease was reported to lapse about 2026-12-23T01:01Z; not re-verified.

### Strategic

Unchanged: get the replacement taxonomy right and leave the drydock on sound evidence. The addendum is the new work meant to prove it. The lesson so far is that well-formed requirements were admitted before the use was understood, so the use comes first from here.

## Current State Summary

Session `091c4e9c-1379-456c-af48-72facb99e468`. This handoff supersedes `20261222T105232Z-exchange-reviewed-and-designed-trial-awaits-ruling.md`, written earlier in the same session, which holds the fuller review.

- The operator gave written direction for this turn: "Operator addendum for the next GZKit turn". It is booked word for word as the `handoff_resume_decided` event of `2026-12-22T10:51:56.309864+00:00` in `.gzkit/ledger.jsonl`. It asked for a review of the seven requirements, a trace of "tranche", and a design for the full exchange, returned before any change.
- All three were returned in the session. The agent then asked to start a trial with numbered addition files, an issued addition counting as the go for its turn.
- The operator answered: "no, with your improved understanding, write a fresh handoff and git sync". The trial was not started. The operator gave no reason, so none is recorded, and neither the file carrier nor the go is ruled.

`data/catalog/`, `src/` and the addendum's spec are as they were at the start of the session. Verified this session: 120 catalog tests pass, `gz validate --catalog` passes, and the guard canary test has its one known failure. Not run: the full unit tier, `gz check`, Behave.

## Important Context

**What the exchange is, from the operator's account.** The handoff is the assistant's short-term memory of the turn just played: what happened, what was decided, what it recommends. Between turns the operator reads it beside the ledger, rulings and code, and appraises it in Workshop. They may then issue an addendum. It extends the handoff and corrects nothing in it. Several may be issued; all stand, in the order given. The next session reads the original and the additions together, and the direction can change the next move. Where an existing rule needs a separate authorization, the agent brings that one decision. The next handoff says what direction it was played from and how that shaped the turn.

**One real use, observed.** The last handoff was written, the operator reviewed it, and their direction arrived as pasted text in the resumed session. It named the handoff's path and commit, left the agent's recommendations standing, replaced its first step and narrowed the turn. No tool showed the direction beside the handoff; the paste and the existing `gz handoff decide` carried it.

**What the admitted requirements get wrong.**
- `REQ-0016` makes the newest entry replace the others; all stand.
- `REQ-0017` refuses `proceed` on a changed handoff; the original is never changed, and Git shows no authored handoff modified since 2026-11-01.
- `REQ-0018` rechecks before a confirmation, and `REQ-0013`, `REQ-0014` and the statement of `OUT-0001` call the direction advisory until confirmed. That comes from a ruling of 2026-12-19, which the operator's newer words appear to replace but have not expressly replaced.
- `REQ-0012` refuses any handoff but the newest; the agent assumed that.
- `REQ-0014` puts the direction above the steps; it comes afterwards.
- `REQ-0015`, nothing added changes nothing, fits as written.
- None has the next handoff name the direction it was played from.

**The agent's proposal, not ruled.** Four behaviors: add, read together, nothing added changes nothing, carry forward. A carrier of one numbered file per addition beside the handoff; the operator preferred a ledger event on 2026-12-19. It was probed only in a throwaway project. Session start has a 4,000-character budget and the operator's direction ran to 4,143, so any carrier needs the full text shown at resume.

**"Tranche".** Retired by W37, yet still dividing work: ten package records in `data/catalog/work_packages.json` define their repair orders as a page's § Tranches, and `docs/governance/harbor-contractor-brief.md` sequences by it. No code branches on it. Which instance the operator saw could not be established. The gap beneath the word is that RP-5's open sixth slice, the catalog verbs after entry, has no repair order. Package, repair order, FIX and task express every case found.

## Decisions Made

- [operator-ruled] The trial of numbered addition files is not started (verbatim: "no, with your improved understanding, write a fresh handoff and git sync").
- [agent-chose] Recorded the "no" as declining the trial as put, not as a ruling against files as the carrier or on whether an addition is the go for its turn, because the operator named neither.
- [agent-chose] Left the earlier handoff of this session as written and superseded it.

## Immediate Next Steps

1. Read this handoff with the operator, together with any direction they add. Do not start the trial, and stop before any freeze.
2. Learn what the operator wants changed in the proposal, or wants instead, before putting the design forward again.
3. Then settle the open decisions in § Pending Work one at a time, the use before the carrier.
4. Only on the operator's word, set the unfit requirements aside, admit the smaller set and correct `docs/design/briefs/SPEC-operator-addendum.md`.
5. Then return to the rest of RP-5: its remaining work named as repair orders, the work order run, and the catalog's edit and withdrawal verbs.

## Pending Work / Open Loops

Decisions the operator holds:
- What carries an addition: a file beside the handoff, a ledger event, or something else.
- Whether an issued addition is itself the go for its turn, or is still confirmed at resume as ruled on 2026-12-19.
- What becomes of `OUT-0001` and its seven requirements. Recommended: move the outcome to `deferred` and admit a smaller one once the use is settled. `REQ-0017` and `REQ-0018` have no successor, and a REQ can only be superseded one for one today.
- When the live uses of "tranche" are reworded, and whether RP-5's remaining work is opened as a repair order first.

Other loops:
- `docs/governance/work-structure-draft.md` defines twelve terms that belong only in the requirements model; advisory in the drydock, a failure at exit.
- The contract line saying `data/catalog/orders.json` is empty is out of date; it holds three orders.
- The proof check of `d5696c59d` does not exempt a superseded REQ.
- Three stale guard canaries await the operator's review: `requirements-catalog-orders`, `requirements-catalog-repair-reqs`, `requirements-catalog-work-packages`.
- The MX lease renewal is on the operator's word through gz-mx.

## Verification Checklist

- `git status -sb` shows `main` level with `origin/main` after the sync.
- `.gzkit/handoffs/addenda/` does not exist: the trial was not started.
- `uv run gz validate --catalog` passes; `git log -1 -- data/catalog` names `23cb54254`.
- `uv run gz wp runs` reports nothing in flight.
- `uv run gz validate --one-home-terms` lists twelve advisory findings, all in the work structure draft.

## Evidence / Artifacts

- `.gzkit/handoffs/20261222T105232Z-exchange-reviewed-and-designed-trial-awaits-ruling.md`
- `.gzkit/ledger.jsonl`
- `docs/design/briefs/SPEC-operator-addendum.md`
- `data/catalog/outcomes.json`, `data/catalog/reqs.json`, `data/catalog/work_packages.json`
- `docs/governance/drydock-taxonomy.md`, `docs/governance/harbor-contractor-brief.md`, `docs/governance/harbor-ro5-work-packages.md`

## Shift Turnover

Composed from the ledger as it stood at 2026-12-22T11:08:16+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

3297 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
