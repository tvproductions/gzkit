---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-12T08:42:26Z'
agent: claude-code
session_id: 6122c40a-0dd0-4673-971a-bb9c0ccd9323
continues_from: .gzkit/handoffs/20261212T083615Z-drydock-goal-work-structures-table.md
---

## The Picture

### Tactical

Now: the founding reading is recorded: gzkit was founded to stop the ADR's x.y.z version drifting from real intent, and the new work structures (release package separate from work and story) answer that founding problem, which is why having them in place is the drydock's one goal. Round 0001's paths are fixed (eb006ddec). Next: the operator's view on the through-line, the OpenCode discrepancy, then the goal-table confirmation, the exit re-cut and RO-0002's disposition.

### Operational

Did not move since 20261212T083615Z: 109 of 115 open contract lines block; the exit is not yet re-cut to the one goal; RO-0002 is held. New beside the drydock: the design council runs one question per round with three independent seats; round 0001 is open and asks the question this session has been working, what the owner most wants out of gzkit.

### Strategic

Moved: the founding words tie the drydock's goal to gzkit's origin. gzkit is cognitive infrastructure so a human and an agent get real work done together without drifting from the human's intent; the release-pegged ADR was the founding drift; the new work structures are its answer. Where gzkit moved away: the operator lost sight of their own intent in its records, and no real project uses it. 1.0's campaign stays parked at 7 of 30.

## Current State Summary

Continues 20261212T083615Z (the drydock's one goal and the old/new work-structure table), written earlier this session. Since then:
(1) Origin had three new commits from another session adding a design council under docs/rnd/design-council/ (charter README.md, round templates, round 0001 "What do I most want out of gzkit?", and the retirement of an A-to-G evaluation brief). At the operator's word the agent read all of it first-hand, including the retired brief through git show a45d20608.
(2) Round 0001's question cited docs/genesis-transcript.md and docs/charter.md, which do not exist; both moved to docs/user/reference/ (baac60a05 and later, traced through git rename history). On "yes, fix the paths" the agent corrected both, leaving the working founding-commit reference git show 04b042817:docs/charter.md unchanged; commit eb006ddec, pushed.
(3) At the operator's word the agent read first-hand the genesis transcript (2026-01-12), the founding charter (04b042817:docs/charter.md) and today's charter overlay (docs/user/reference/charter.md), and gave the reading recorded in Important Context. The operator asked for it to be written to this handoff.
RO-0002 stays held. No code, catalog or ledger work under RP-0012.

## Important Context

THE FOUNDING READING (genesis transcript, founding charter and today's charter, read first-hand 2026-12-12).

What the operator said at the start:
- The problem: "I need a better system, my use of x.y.z in airlineops drifted from the real intent." And: "I am trying to use GovZero in two projects." And: "I find that agents need guardrails."
- Why: "I NEED all three though and your feedback tells me that gzkit is bridging/spanning vital concerns - bringing the human and claude into an alignment that allows for work to get done."
- The chosen definition: "cognitive infrastructure for extended human-AI collaboration—a protocol that preserves human intent across agent context boundaries, gives agents constraints to reason against, creates verification loops both parties trust, and reserves final judgment for humans."
- The founding charter adds: "This is not governance in the compliance sense." And its first principle: "Governance is verification, not celebration."

In a few plain sentences: the operator wanted gzkit so that a human and an agent could get real work done together, on real projects (airlineops, FlightOps), without the work drifting from the operator's intent. It would carry intent across sessions, give agents clear limits, verify the work in ways both trust, and leave final judgment with the human.

Where gzkit serves that today: final judgment stays with the operator (Gate 5 is now universal; the founding charter applied it to the heavy lane only); verification both can trust (the ledger, tests that must catch a violation, mutation proofs).

Where it has moved away: (a) intent no longer survives the boundary for the human: it is carried for the agent in thousands of pages, while the operator lost the picture of their own project, the founding promise failing in reverse; (b) it no longer serves real work: built for two projects, airlineops is paused and the campaign says gzkit's "only consumer is its own construction"; (c) governance has drifted toward what the founding charter warned against, though today's charter still holds "Ceremony must earn its place."

The through-line: the founding problem was "my use of x.y.z in airlineops drifted from the real intent", the ADR's version number tangled with releases. On 2026-10-30 the operator named the same failure: "pegging a release to that ADR." The new work structures, with the release package separate from the work and from the story, are the answer to the problem gzkit was founded to solve. That is why having them in place is the drydock's greatest need (the one goal in 20261212T083615Z). The agent asked whether this through-line matches the operator's view; the operator's answer was to write it here, so whether it matches remains open.

THE DESIGN COUNCIL (docs/rnd/design-council/README.md): a board-plus-advisory council; the owner decides. Seats Fable, Astra and Gemini each answer one question per round independently, read-only, under 800 words, one recommendation with its strongest counter-argument and what would change the seat's mind. The owner writes decision.md (one small step, one decision seen through, or no action yet); the next round waits until that is seen through or dropped. Opus is gzkit's main actor and carries out decisions; it is not a seat and should not write a seat answer. Round 0001 asks "What do I most want out of gzkit?", answered from the owner's recorded words. The retired brief's owner context: the work-order pipeline is the most valuable part of gzkit, with the instruction-component library; GZ Lite exists and the owner can build real projects with it; airlineops is paused; it floated, undecided, keeping gzkit as a reference quarry or folding its best parts into GZ Lite.

Open discrepancy: the retired brief says gzkit targets three harnesses, Claude Code, Codex and OpenCode; the ruling of 2026-08-29 says "we are supporting claude and codex - that's it", and no ruling, AGENTS.md or data/vendor-manifest.json mentions OpenCode. Either a ruling is missing or the brief is wrong; the operator has not ruled.

## Decisions Made

- [operator-ruled] Read the design council round first-hand (verbatim: "read the design council round yourself").
- [operator-ruled] Correct round 0001's two moved context paths (verbatim: "yes, fix the paths").
- [operator-ruled] Read the genesis transcript and both charters first-hand (verbatim: "read the genesis transcript and charter yourself").
- [operator-ruled] Write the founding reading to a fresh handoff and git sync (verbatim: "write that to a fresh h/o and git sync").
- [agent-chose] Left round 0001's founding-commit reference unchanged because git show 04b042817:docs/charter.md resolves; only the two current-path references were broken.
- [agent-chose] Did not write a council seat answer: the charter makes Opus the actor that carries out decisions, not a seat.

## Immediate Next Steps

1. Put to the operator whether the through-line holds: the new work structures answer the founding x.y.z drift problem (Important Context).
2. Put the OpenCode discrepancy to the operator for a ruling: Claude and Codex only (2026-08-29), or three harnesses as the retired council brief says.
3. Then the steps carried from 20261212T083615Z for the operator's ruling: confirm the goal table on a fresh day; whether to re-cut the drydock's exit to the one goal; RO-0002's disposition (finish or set aside).

## Pending Work / Open Loops

- Design council round 0001 is open with no seat answers yet; the seats are the operator's to start, using the prompt in docs/rnd/design-council/README.md.
- RO-0002-landed-work-close stays commenced and acceptance-ready, on hold: human review question 2 unanswered; the __main__-guard quality finding undisposed.
- The OpenCode discrepancy awaits the operator's ruling.
- Carried from 20261212T083615Z: the drydock's exit not yet re-cut to the goal; GHI #1450 and GHI #1451 attached to RP-0012 without orders; AGENTS.md describes only the old ADR/OBPI world; the MX session lock renews only on the operator's word.

## Verification Checklist

- uv run gz handoff resume
- test -f docs/user/reference/genesis-transcript.md and test -f docs/user/reference/charter.md both succeed
- git show 04b042817:docs/charter.md prints the founding charter
- git log --oneline -3 shows eb006ddec, the round 0001 path fix
- git status -sb shows main level with origin/main after the sync

## Evidence / Artifacts

- `docs/user/reference/genesis-transcript.md` (the founding conversation, 2026-01-12)
- `docs/user/reference/charter.md` (today's charter overlay)
- `docs/rnd/design-council/README.md` (the council charter)
- `docs/rnd/design-council/rounds/0001-what-i-want/question.md` (round 0001, paths corrected in eb006ddec)
- `docs/governance/build-to-1.0-campaign-2026-09-20.md` (the reckoning: gzkit's only consumer is its own construction)
- `docs/rnd/four-records.md` (the operator's 2026-10-30 account: pegging a release to that ADR)
- `.gzkit/handoffs/20261212T083615Z-drydock-goal-work-structures-table.md` (the one goal and the old/new table)

## Shift Turnover

Composed from the ledger as it stood at 2026-12-12T08:42:26+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- `RO-0002-landed-work-close` (RP-0012-contractor-kit) commenced

## Settled Rulings

3112 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
