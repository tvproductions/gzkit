---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-22T10:08:39Z'
agent: claude-code
session_id: 0db921b6-0bae-4bc7-8127-0f8f84e3c3f0
continues_from: .gzkit/handoffs/20261222T093214Z-rp5-work-order-freezes-live-admissions-next.md
---

## The Picture

### Tactical

The Operator Addendum is not built. No command records one, no handoff expects one, and resume shows none. What exists is its catalog paperwork: a capability, an outcome and seven requirements, written today. While writing them the agent misread what an addendum is, three times. Three replacement requirements are drafted and not admitted. Next: read this handoff together and decide what the addendum is, in the operator's own terms, before any more requirements.

### Operational

RP-5 is still the front. The live catalog has its first records, and nothing is frozen, ordered or dispatched. The work order run (dispatch, block, unblock, acceptance, Gate 5) is still not built, so the addendum could not be delivered yet even with perfect requirements. The order after RP-5 is unchanged. 46 contract lines block and 119 are open. At risk: the MX lease lapses about 2026-12-23T01:01Z; every commit of the day is local; one guard canary test fails.

### Strategic

Unchanged since 20261222T081551Z-larger-picture-booked-rp5-next.md: the full replacement taxonomy in place at the exit, proven by one real piece of new work and one real repair. The addendum is that new work, and today was the catalog's first live use. It showed that the intake can admit well-formed requirements that miss what the operator means.

## Current State Summary

Session `0db921b6-0bae-4bc7-8127-0f8f84e3c3f0`, after `20261222T093214Z-rp5-work-order-freezes-live-admissions-next.md`.

**Is the addendum in place? No.** `gz handoff` has list, resume, rulings, create, decide, authorize and archive, and no verb for an addendum. The handoff template, the validator, the `gz-session-handoff` skill, resume and the session-start text know nothing of it. To give direction between sessions today, the operator says it in the next session, where `gz handoff decide` books the words.

**In the live catalog, committed:**
- `SES1`, the session handoff capability (`7352aafd1`).
- `OUT-0001-operator-addendum`, code `SES1.1`, `queued` (`6684b1ef3`).
- `REQ-0012-record-direction`, `REQ-0013-show-direction-at-resume`, `REQ-0014-announce-direction-at-session-start`, `REQ-0015-no-direction-changes-nothing`, `REQ-0016-latest-direction-is-effective`, `REQ-0017-changed-handoff-needs-fresh-direction`, `REQ-0018-recheck-before-booking` (`e683c5cd7` to `23cb54254`).

**Also landed:**
- `d5696c59d`: a user-facing outcome owes its scenarios and tests once a REQ is SATISFIED or the outcome `verified`, not at admission. Before it, no user-facing outcome with a BEHAVIOR REQ could be admitted.
- `778eb7454`: the live-store tests hold each record to an admission, and emptiness is read on a fresh project. `7352aafd1` landed with the old test failing.
- `2d644e7c4`: the spec's changed-handoff rule reworded, now itself out of date.

Verified: 247 related tests passing after each admission, `gz validate --catalog`, and for the check change lint, types, the strict docs build and `features/catalog.feature`. Not run: the full unit tier, `gz check`, the whole Behave suite. No independent review was run.

## Important Context

**The confusion, in order.** The agent wrote requirements from the 2026-12-19 spec without asking the operator to describe the use.

1. It drafted a rule refusing corrections and every decision on a handoff whose text had changed. The operator: *"this seems odd"*, *"this prohibits the workshop?"* The agent softened the rule and admitted it as `REQ-0017`, still guarding against edits to the handoff.
2. The operator: *"It sort of still doesn't make sense. An addendum is not a change. It's putting more afterwards. I'm not looking to change the original handoff. I'm looking to add to it."* The agent then saw that `REQ-0016` makes a second entry replace the first, which is a correction and not an addition. The operator ruled that each entry adds, all stand and nothing is refused.
3. The agent drafted replacements that still carried a notice for a changed text and a choice of handoff. The operator described the Workshop: *"We review the handoff to see if we don't need to adjust direction, but it's done on an amendment to the original handoff. Nothing refutes or changes the veracity expressed within the handoff at the time it's read. It's just there to shape next steps, like a true play-by-email gameplay would proceed. I can't change what happened in the prior turn. I can only plan for actions in subsequent turns."*

**The agent's present reading, not confirmed by the operator:** the handoff is the turn just played and is never revised; the Workshop is where that turn is read; the addendum is the operator's orders for the next turn, added after it; the next session plays from both.

**What in the committed work does not fit that reading:**
- `REQ-0016`, newest entry in effect, and `REQ-0017`, the changed-text refusal, contradict the operator's words.
- `REQ-0012` refuses an addendum on any handoff but the newest. If the command always adds to the latest handoff, there is nothing to refuse.
- `REQ-0013`, `REQ-0014`, `REQ-0018` and the outcome's statement call the direction advisory until confirmed, from a 2026-12-19 ruling. Whether orders for the next turn need confirming again is not something the agent asked.
- `REQ-0014` puts the direction above the handoff's steps; the operator says it comes afterwards.
- The spec, `docs/design/briefs/SPEC-operator-addendum.md`, is built on corrections, digests and refusals throughout.

A REQ cannot be edited or withdrawn yet; it can only be superseded, and it stays in the store. A freeze already refuses a superseded REQ. The proof check of `d5696c59d` does not yet exempt one, so it would owe tests once its outcome is `verified`.

## Decisions Made

- [operator-ruled] The order of work (verbatim: "live catalog admissions first, stop before any freeze").
- [operator-ruled] The BDD proof timing (verbatim: "yes, fix the check timing to match decision 10").
- [operator-ruled] The addendum's nature (verbatim: "An addendum is not a change. It's putting more afterwards. I'm not looking to change the original handoff. I'm looking to add to it.").
- [operator-ruled] Entries (verbatim: "yes, each entry adds, all stand, nothing is refused"). It replaces the 2026-12-19 ruling that the latest entry shows as effective.
- [operator-ruled] The Workshop (verbatim: "Nothing refutes or changes the veracity expressed within the handoff at the time it's read. It's just there to shape next steps, like a true play-by-email gameplay would proceed. I can't change what happened in the prior turn. I can only plan for actions in subsequent turns.").
- [operator-ruled] What comes next (verbatim: "Do a fresh handoff now describing the confusion that's arisen during this turn. And we're going to look at the work within the handoff.").
- [agent-chose] A SATISFIED REQ also owes its outcome's feature file, since its scenario stands in it.
- [agent-chose] The three replacement drafts were left unadmitted: the operator answered the last request for them with this handoff, not with a yes.

## Immediate Next Steps

1. Read this handoff with the operator, § Important Context first. Ask them to describe one real use from start to finish: where they read the handoff, where they write, and what the next session does with it. Draft nothing before that.
2. From that account, settle whether the addendum needs confirming in the next session at all, and whether it is a ledger entry or text kept after the handoff. Both were settled on 2026-12-19 under the reading now in doubt.
3. Then decide what to do with `OUT-0001` and its seven REQs: supersede the ones that do not fit, each on the operator's word, or set the outcome aside and start it again smaller. Recommended: far fewer requirements.
4. Correct the spec to match, and exempt superseded REQs from the proof check, tests first.
5. Only then return to the rest of RP-5: the work order run and the catalog's edit and withdrawal verbs.

## Pending Work / Open Loops

- Three replacement drafts, not admitted: `addendum-adds-to-handoff` for `REQ-0012`, `every-entry-stands` for `REQ-0016`, `handoff-stands-as-written` for `REQ-0017`. They exist only in the session's chat, and step 1 may make them moot.
- Dropping the text-change check asked for on 2026-12-19 was put to the operator and not answered.
- The nine-criteria review of the REQs is on hold until the wording is settled.
- Three guard canaries are stale: `requirements-catalog-orders`, whose test `049192bea` removed, `requirements-catalog-repair-reqs` and `requirements-catalog-work-packages`. Recorded as a defect insight; rebinding needs the operator's review before the exit.
- The MX lease lapses about 2026-12-23T01:01Z; renewal is on the operator's word through gz-mx.
- Nothing was pushed; whether to push is the operator's call.
- `docs/governance/work-structure-draft.md` stays untracked, awaiting the operator.
- The session-exit bookmark `20261222T094104Z-session-exit-bookmark.md` held nothing live and is committed with this handoff.

## Verification Checklist

- `uv run gz handoff --help` lists no addendum verb.
- `uv run gz validate --catalog` passes, its `catalog-bdd` advisory naming `SES1.1` and `REQ-0012` to `REQ-0017`.
- `uv run gz wp runs` reports nothing in flight.
- `uv run -m unittest tests.governance.test_catalog tests.governance.test_catalog_edges tests.commands.test_catalog_req` passes.
- `uv run -m unittest tests.governance.test_guard_canaries` fails on the three stale canaries alone.
- `git status --short` lists only `docs/governance/work-structure-draft.md`.

## Evidence / Artifacts

- `data/catalog/capabilities.json`, `data/catalog/outcomes.json`, `data/catalog/reqs.json`
- `docs/design/briefs/SPEC-operator-addendum.md`
- `src/gzkit/catalog_ledger.py`, `src/gzkit/governance/trust_audits/catalog.py`, `src/gzkit/governance/trust_audits/catalog_edges.py`
- `tests/governance/test_catalog.py`, `tests/governance/test_catalog_edges.py`, `tests/commands/test_catalog_admit.py`
- `.gzkit/insights/agent-insights.jsonl`

## Shift Turnover

Composed from the ledger as it stood at 2026-12-22T10:08:39+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

3291 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
