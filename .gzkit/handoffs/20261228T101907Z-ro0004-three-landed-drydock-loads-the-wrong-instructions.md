---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-28T10:19:07Z'
agent: claude-code
session_id: f900af6e-f236-429a-a3f7-771a7d46c28f
continues_from:
- .gzkit/handoffs/20261223T104109Z-ro0004-requirements-reviewed-freeze-awaits-ruling.md
- .gzkit/handoffs/20261224T013635Z-session-exit-bookmark.md
---

## The Picture

### Tactical

Three of RO-0004's five requirements are on main: catalog records can be edited on the record, a freeze locks them, and an interrupted edit can be finished. Reopen and withdraw are left. Before that work resumes, the operator needs to settle which instructions a drydock session loads. Three options are drafted and none is ruled.

### Operational

Path 1 of five is done. RO-0004 is part of path 3, taken early because its withdraw command is what lets the Operator Addendum's new outcome replace OUT-0001. After it closes come path 2 and the rest of path 3, then the repair path, the release path, the exit work and the sea trial. 46 lines block return to service. What is in the way is weight: normal-operation instructions, loaded every session, pull the agent into reviews and evidence the drydock's rulings dropped.

### Strategic

The aim is unchanged: replace the ADR-to-OBPI process with one that works end to end, and return to service on sound evidence. After 68 days the main risk is no longer the design. It is that the old process's instructions still run the shop that is replacing it. Fixing that would speed every remaining path, and it is also a small trial of what the finished system needs: only the instructions that apply, loaded when they apply.

## Current State Summary

**The problem to settle first: the drydock loads the instructions of normal operation.** Every session in this repository starts with the full civil-rule contract, and the drydock's own rulings, which override much of it, sit in a contract too long to read. The agent follows what is loaded. The operator, 2026-12-28, verbatim: *"We've had a active conversation to try to remove or at least reduce all of the instructions files that are there for normal non-dry doc operations, and you onboard them at every turn, and it makes this stuff difficult. And if I tell you to drop it, then you've got contradictions. So I don't know what to do."* It is unruled. § Important Context holds the facts and three options.

**The work.** `RO-0004-catalog-verbs-after-entry` is commenced in `RP-0005-work-packages`. Three of its five requirements are on main in `18bb7fa5c`: REQ-0024 (governed edit), REQ-0025 (freeze lock) and REQ-0023 (safer resumes, waived in one case as DFS-1). REQ-0026 (reopen) and REQ-0027 (withdraw) are not started. The full suite on `cf401075e` fails exactly the 11 tests known from before this work; `gz validate --catalog` passes. The maintenance lease was renewed on 2026-12-28 for 24 hours.

## Important Context

**What a drydock session loads, measured 2026-12-28.**

- Every session: root `AGENTS.md`, 24,956 bytes, and `CLAUDE.md`, 2,646 bytes. Neither has a drydock form.
- On touching a matching file: 27 rule files under `.claude/rules/`, about 170 KB together.
- On package work: the `gz-wp` skill, 19,692 bytes. It is the instruction sheet for the `gz wp` commands, which keep packages, orders, requirements and dispatches; the skill is text, the commands are the tooling.
- Hooks: 24 commands registered in `.claude/settings.json`. Most guards are advisory here, but the hooks still run and some still refuse a call.
- The drydock's own rules: `docs/governance/harbor-pilotage-candidate-2026-10-15.md`, 573,608 bytes. Nothing loads it. The banner each turn names it and says little of what it suspends.

**Where the two contradict.**

| Loaded instruction | Drydock ruling |
|---|---|
| "The most thorough and comprehensive fix is always preferred"; fix every defect found, at once | A finding that does not block return to service goes on the list (2026-10-17, 2026-12-06) |
| Write the failing test first | "no commit witness, no `gz check`, no failing test first" (2026-10-25) |
| Review each unit: specification, then quality | One independent review per path, no per-task reviewer (2026-12-20) |
| Every registered claim has a canary | No control landed from here on owes one (2026-12-20) |

**What it cost.** The agent ran nine reviews and six correction rounds on three requirements, added two canaries that were not owed, and brought the operator decisions about cases that need a hand-corrupted file.

**Three options, for the operator. None is ruled.**

- **A. A short drydock `AGENTS.md` that replaces the normal one while the marker is open** (the operator raised it: *"I don't know if we should just lower the shields and have like a dry dock specific agents.md and just leave it be, you know, like literally turn down everything."*). One page: the floor's five guards, what is suspended, the five paths, how an order runs. The rule files stop loading too. The normal set returns at `gz mx exit`. The agent's recommendation, because nothing contradictory is left to load. Cost: a way to swap and restore the files, and `gz validate --invariant-coherence`, which compares `AGENTS.md` with its source, must accept the drydock form.
- **B. Keep the files and print the drydock's rules in the banner each turn,** saying they win. Small and quick, through `.claude/hooks/mx-awareness.py`. The contradictions stay loaded, and the agent still has to choose.
- **C. Leave it and correct as it goes.** This is what has not worked.

**What bears on it.** The operator moved context budgets out of the drydock on 2026-12-17 (*"move context budgets out of the drydock"*); that ruling concerned size limits, and this concerns which instructions apply. The contract allows no widening of scope before the exit except by a ruling, so A or B needs the operator's word. No control is removed: a file set aside returns at the exit. The floor stays on under every option.

**A second problem of the same kind.** The runtime allows two correction rounds per requirement, so each late finding became an operator decision. One review at the end of an order avoids that.

## Decisions Made

- [operator-ruled] Book the change order and RO-0004's freeze (verbatim: "yes, book both acts as drafted, commit and push").
- [operator-ruled] Commence RO-0004 with no safeguard switched off (verbatim: "yes").
- [operator-ruled] The verb names `gz wp req new --resume`, `gz wp req record-start` and `gz wp req accept-start` (verbatim: "A", to each).
- [operator-ruled] The first build was stopped (verbatim: "VIBE CODING"), then: "continue, do it right" and "continue, resurrect from the ashes the true path that does not stray into vibe coding."
- [operator-ruled] The ledger names `repair_req_started`, `repair_req_start_accepted` and `reopened` stand (verbatim: "A").
- [operator-ruled] Only a void unlocks; a discharged freeze, landed close or withdrawal still locks (verbatim: "A").
- [operator-ruled] A catalog requirement whose admission is voided is no member of its outcome, with the known limit recorded (verbatim: "A", to "It doesn't belong").
- [operator-ruled] REQ-0023 is waived in one case, a value the schema passes and the model refuses, until a superseding requirement holds (verbatim: "A"; booked as DFS-1 and the departure exit).
- [operator-ruled] The 20 repair requirements' starts are booked, REQ-0001 to REQ-0011 unverified and REQ-0019 to REQ-0027 proven (verbatim: "yes").
- [operator-ruled] The canaries `requirements-catalog-booked-form` and `requirements-catalog-lock` are reviewed (verbatim: "I do."). The same message corrected the agent: "I thought we were trying to move away from having canaries in dry dock".
- [operator-ruled] Commit and push the build, and renew the lease (verbatim: "yes, renew mx.").
- [operator-ruled] Write a fresh handoff, git-sync, and pose the instructions problem in it (verbatim: "Definitely do a fresh handoff and a git sync and pose this problem in the handoff.").
- [agent-chose] The agent proposed a drydock rule in the `gz-wp` skill. The operator did not take it up, and nothing was added.
- [agent-chose] Findings that no requirement covers went on the order's list as DSC-0001 to DSC-0013, each due by the closing review unless its line says otherwise.

## Immediate Next Steps

1. Put the instructions problem to the operator before any other work: options A, B and C in § Important Context, one question. Until it is ruled, treat the contract's § What is suspended, and what is not, and its rulings of 2026-12-20 (*Finishing the drydock*) as outranking the general contract wherever they conflict.
2. Build REQ-0026-catalog-reopen-named and REQ-0027-catalog-withdraw-undelivered from their frozen text in `data/catalog/reqs.json`, with their tests, one booked Implementer dispatch each and no review in between. Their new files (manual pages and tests for reopen and withdraw) need one change order on the operator's words.
3. Run the order's one closing review, an `adversarial` receipt covering every requirement except the waived REQ-0023, then the inspections, then the operator's Gate 5. Bring the DSC list to that review and sort it once: blocks return to service, or carried.
4. Then path 2, identity and decisions, unless the operator orders otherwise.

## Pending Work / Open Loops

- The instructions problem above, unruled.
- 46 contract lines block return to service: path 2 holds 5, path 3 holds 14, path 4 holds 6, path 5 holds 6, exit work holds 15. RO-0004 targets lines 3033, 3048 and 3083.
- DSC-0001 to DSC-0013 on RO-0004 are open. DSC-0006 is repaired in `75e9a3b3b` and still open, because a line clears only on a maintenance entry, a cleared tag or an open issue.
- A later order owes the requirement that supersedes REQ-0023 (DFS-1).
- The operator may accept the 11 unverified starts at any time; until then those requirements take no edit.
- Eight decisions of the contract rewrite, `docs/governance/harbor-contract-rewrite-draft-2026-12-23.md`, are open. Its short text could be the source of a drydock `AGENTS.md`.
- CI on main is red from the 11 known failures. The exit bookmark of 2026-12-24 is folded in here; it held nothing further.

## Verification Checklist

- `uv run gz wp order show RO-0004` reads commenced, with five requirements in its baseline.
- `uv run gz wp runs` reads the order as not blocked.
- `uv run gz validate --catalog` passes and lists 11 unverified starts.
- `git rev-list --left-right --count origin/main...HEAD` reads 0 and 0.
- `wc -c AGENTS.md CLAUDE.md .claude/rules/*.md` repeats the measurement.
- Before pushing code, run the full unit suite on the exact commit; 11 failures are known.

## Evidence / Artifacts

- `src/gzkit/commands/catalog_edit.py`, `src/gzkit/catalog_ledger.py` and `src/gzkit/commands/catalog_intake.py`: the edit, the lock and the resumes.
- `docs/governance/ro-0004-replacement-requirements-draft-2026-12-23.md`: the requirements' definitions and this session's rulings on them.
- `docs/governance/harbor-pilotage-candidate-2026-10-15.md`: the contract in force.
- `docs/governance/harbor-contract-rewrite-draft-2026-12-23.md`: the short rewrite, a draft.
- `.claude/hooks/mx-awareness.py` and `.claude/settings.json`: the banner and the hooks.
- `.gzkit/insights/agent-insights.jsonl`: the two corrections of 2026-12-27 and the one of 2026-12-28. The last says eight reviews; the count is nine.

## Shift Turnover

Composed from the ledger as it stood at 2026-12-28T10:19:07+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- `RO-0004-catalog-verbs-after-entry` (RP-0005-work-packages) commenced

## Settled Rulings

3342 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
