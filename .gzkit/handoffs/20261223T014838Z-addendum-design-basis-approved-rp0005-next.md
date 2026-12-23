---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-23T01:48:38Z'
agent: claude-code
session_id: 474191a6-0db4-451d-b63e-4995c15dd75c
continues_from: .gzkit/handoffs/20261222T110816Z-exchange-understood-trial-declined-carrier-open.md
---

## The Picture

### Tactical

The operator approved a design basis for the Operator Addendum: the outcome wording, four requirements and the rules for how additions apply, carry and are accounted for. Nothing is built, admitted or frozen. Next: bring the operator the first separate decision, starting RP-0005 so its catalog verbs can be built.

### Operational

RP-0005 is the front. Its catalog verbs after entry come first, because the withdraw verb is what retires `OUT-0001`; the approved outcome is admitted after that. In the way: RP-0005 is not initiated and carries no issue, and the repair order needs both. The MX lease expired on 2026-12-23 and awaits the operator's word to renew.

### Strategic

Unchanged: get the replacement taxonomy right and leave the drydock on sound evidence. The addendum stays the new work meant to prove it, and its design now starts from the operator's own account of use. Last described in 20261222T110816Z-exchange-understood-trial-declined-carrier-open.md.

## Current State Summary

Session `474191a6-0db4-451d-b63e-4995c15dd75c`, resumed from `20261222T110816Z-exchange-understood-trial-declined-carrier-open.md`.

**Direction this turn was played from, and what was done with it.** The first is booked word for word as the `handoff_resume_decided` event of `2026-12-23T01:22:02.389603+00:00` in `.gzkit/ledger.jsonl`; the later ones arrived as pasted text in the session and their ruling words are in § Decisions Made.
- Finish the review: done. A disposition for each of `REQ-0012` to `REQ-0018`, the live and historical uses of the retired slice word, and one worked turn were returned.
- Design the native exchange, draft the outcome and four requirements, and place RP-5's unrecorded work: done.
- Use the obligation's name for RP-0005 and list the live passages: done; the list is in § Important Context.
- Revise discovery and accounting, shown on two chains and an interrupted turn: done, by prototype.
- Carry the approved basis here, with two clarifications: done, in § Important Context.
- Still open, needing the operator: every item in § Pending Work.

**State.** No requirement, outcome, package, order, document or code was changed. The writes are ledger rows and this handoff. Two prototypes ran in throwaway clones, since deleted. Not run: the unit tier, `gz check`, Behave.

## Important Context

### Approved design basis for replacing `OUT-0001` (basis only)

**Outcome.** The operator adds direction to a finished handoff in their own words. The next session reads the original and every addition that applies to it together, in order, as direction already given, and the next handoff says what was done with each. When no additions are open anywhere, handoffs work exactly as they do today.

**The four requirements.**
1. **Add direction.** An addition is kept in the operator's exact words against the handoff they name, which stays as written. A second addition leaves the first unchanged. Naming an older handoff is accepted; the output names the handoff that will resume and says the addition will not apply there unless carried.
2. **Read together.** Resume shows the handoff as written and every addition that applies to it, in full and in order, as direction already given.
   - Open additions follow the continuation link.
   - Additions open elsewhere appear in a separate notice, with source and a way to carry them. They are not applied, and the current chain's direction stays clear.
   - Before repeating work, the agent reconciles pending direction with the ledger and the worktree, since an interrupted session may already have acted on it in part or whole.
   - Session start gives both counts and where to read them, within its budget.
   - The agent asks only for an authorization GZKit already requires.
3. **No addition, no change.** When no additions are open anywhere, create, resume, session start and `gz handoff decide` behave exactly as they do today.
4. **Account for each.** The next handoff says, for each addition that applied, what was done, what could not be done and why, or what needs the operator's decision. A missing account never blocks the handoff; it is surfaced there and at the next resume. Every addition not marked done carries forward.

**Which additions apply to a resumed handoff.** Only one attached to it; one still open on the handoff it continues and given before it was written; or one the operator carried to it. They follow the existing `continues_from` link. A `done` account stops an addition; anything else moves on. Carrying moves an addition, so it no longer applies where it came from.

**Mechanism.** The words live on the ledger; the handoff file is never touched. Three new events: added, carried, accounted for. A new verb, working name `add`, under `gz handoff`. `gz handoff decide` stays the record of the session's transit decision. There is no newest-only refusal for additions; the one in `decide` keeps its own reason (GHI #795).

**Agent's reading of the reconcile clause, not ruled.** A lost session leaves no reliable signal, so the prompt to check the ledger and worktree would appear whenever any addition applies.

**Prototype evidence.** Real handoff functions, throwaway clones. Text, a 4,143-character one included, came back exact and in order. Unrelated chains did not steer each other. A late addition to an older handoff was listed, not applied. A handoff with a missing account was written with a warning and the addition carried forward. Two additions still applied after 22 more links, past the 20-link limit of resume's own lineage walk, so the build must not reuse that limit. The reconcile prompt was not prototyped.

**Implementation verification must include** the session-start display and simultaneous writes, neither tested. Also: print additions raw, since resume wraps long lines.

**Known limits.** A session that forgets its continuation link leaves additions listed as elsewhere until carried. An addition elsewhere has no dismissal. No tool can check that an account is true.

### RP-0005 — catalog verbs after entry

**Obligation.** Once an outcome or requirement is in the catalog, it can be edited, reopened or withdrawn through a verb, and a frozen order's requirements are locked. It is the open blocking line at `docs/governance/harbor-pilotage-candidate-2026-10-15.md:3033`, under the change order of 2026-10-30.

**Carried by** the proposed repair order `catalog-verbs-after-entry` in `RP-0005-work-packages`. In scope: the edit, reopen and withdraw verbs, the edit event and the freeze lock. Landed already: moving an outcome, `gz catalog transition`. Overtaken by the rulings of 2026-12-16 and 2026-12-22: package close moving its outcome. The planned withdraw verb retires a whole outcome, never one requirement, so `OUT-0001` is withdrawn whole and the new outcome admitted; earlier handoffs implied otherwise.

**Live passages still directing work by the old wording.** Each says "the catalog verbs after entry" until the order exists, then its actual ID:
- `docs/governance/harbor-pilotage-candidate-2026-10-15.md` lines 479, 482, 3048
- `data/catalog/work_packages.json` lines 224, 225, 549
- `docs/governance/harbor-contractor-brief.md` lines 13, 17
- `docs/governance/harbor-ro5-work-packages.md` lines 94, 102
- `docs/governance/harbor-ro13-mode-contract.md` line 41
- `docs/governance/harbor-ro14-obpi-forward-migration.md` lines 165, 170
- `docs/user/manpages/wp-req-new.md` line 59

Contract line 3033 already uses the obligation's name; it needs the ID, and a correction for the landed and overtaken parts. Kept as written, being dated: contract 1083 and 1194; `harbor-ro5-work-packages.md` 8 and 83; `harbor-ro13-mode-contract.md` 8 and 22; `harbor-ro12-contractor-kit.md` 606; `harbor-ro7-placement.md` 85; handoffs, ledger and R&D records.

Source note: the old wording is "tranche 6" beside RP-5, RO-5 or RP-0005. Beside RP-9 or RP-15 it means other work.

## Decisions Made

- [operator-ruled] The design basis for replacing `OUT-0001` (verbatim: "I approve sections 1 and 2 as the design basis for replacing `OUT-0001`, with two clarifications. Match the outcome wording to the third requirement: when no additions are open anywhere, behavior stays exactly as it is today. When additions are open elsewhere, show the separate notice while keeping the current chain’s direction clear. After an interruption, reconcile pending direction with the ledger and worktree before repeating work.").
- [operator-ruled] The reach of that approval (verbatim: "This approval is for the design basis only. Keep the stop before freeze and bring back any catalog or implementation decision separately.").
- [operator-ruled] Implementation verification of the addendum (verbatim: "Include session-start display and simultaneous writes in implementation verification.").
- [operator-ruled] An addition is direction already given (verbatim: "On resume, read them as direction I’ve already given. If a specific action still requires authorization under GZKit’s rules, bring me that decision."). It replaces the 2026-12-19 ruling that an addendum is advisory until confirmed.
- [operator-ruled] The numbered files (verbatim: "The numbered-file trial remains declined.").
- [operator-ruled] The transit decision's record (verbatim: "Keep gz handoff decide for recording the session’s transit decision.").
- [operator-ruled] A missing account (verbatim: "Keep normal handoff creation available when an addition still needs an account. Surface the omission and carry the item forward.").
- [operator-ruled] RP-0005's wording (verbatim: "Use the obligation’s name until the repair order exists, then point those passages to its actual ID. Preserve the dated records as written.").
- [agent-chose] Recommended the RP-0005 repair order before the addendum's own build, because it supplies the verb that withdraws `OUT-0001`.

## Immediate Next Steps

1. Read this handoff with any direction the operator adds. Before repeating anything, check the ledger and the worktree. Stop before any freeze.
2. Ask the operator whether to initiate `RP-0005-work-packages`. It is one decision and changes no code.
3. If yes, file the issue for the catalog verbs after entry through `ghi-author`, attach it to the package, and bring the operator the draft repair requirement and the order `catalog-verbs-after-entry` before opening it.
4. Once the order has an ID, bring the operator the passage updates listed in § Important Context.
5. After the withdraw verb lands, and only on the operator's word, withdraw `OUT-0001`, admit the approved outcome and its four requirements, and correct `docs/design/briefs/SPEC-operator-addendum.md`.

## Pending Work / Open Loops

Decisions the operator holds, each brought separately:
- Initiating RP-0005, then opening its repair order.
- The names of the addendum's verb and its three ledger events.
- Withdrawing `OUT-0001` and admitting its replacement.
- Any freeze.
- Renewing the expired MX lease, through gz-mx.

Other loops:
- `docs/design/briefs/SPEC-operator-addendum.md` still describes the older design: latest entry in effect, advisory until confirmed.
- `RP-0011-intake`'s procedure says none of its work has landed, but its capability records and `gz catalog admit` exist.
- Other packages' open slices, in RP-0004, RP-0006, RP-0013, RP-0014 and RP-0015, have no order records. Order records have no sequence field, so order across packages lives only in `docs/governance/harbor-contractor-brief.md`.
- `.gzkit/skills/airlineops-parity-scan/SKILL.md` line 125 directs work by the retired slice word and names no issue or order at that step.
- `docs/governance/work-structure-draft.md` defines twelve terms that belong only in the requirements model.
- Three stale guard canaries await review (GHI #1448).

## Verification Checklist

- `git log -1 -- data/catalog` names `23cb54254`: the catalog is unchanged.
- `uv run gz wp show RP-0005` reads not initiated.
- `uv run gz validate --catalog` passes.
- `uv run gz handoff --help` lists no `add` verb: the design is not built.
- `grep 2026-12-23T01:22:02.389603 .gzkit/ledger.jsonl` returns the direction this session was played from.

## Evidence / Artifacts

- `.gzkit/ledger.jsonl`
- `.gzkit/handoffs/20261222T110816Z-exchange-understood-trial-declined-carrier-open.md`
- `docs/design/briefs/SPEC-operator-addendum.md`
- `data/catalog/outcomes.json`, `data/catalog/reqs.json`, `data/catalog/orders.json`, `data/catalog/work_packages.json`
- `docs/governance/harbor-pilotage-candidate-2026-10-15.md`, `docs/governance/harbor-ro5-work-packages.md`, `docs/governance/harbor-contractor-brief.md`
- `src/gzkit/handoff_api.py`, `src/gzkit/handoff_resume_gate.py`, `src/gzkit/session_start.py`

## Shift Turnover

Composed from the ledger as it stood at 2026-12-23T01:48:38+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

3305 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
