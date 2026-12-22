---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-22T07:49:45Z'
agent: claude-code
session_id: f3bf64c6-c413-4095-9ade-7d66e25147b4
continues_from: .gzkit/handoffs/20261222T005928Z-chat-course-folded-rulings-booked-audit-next.md
---

## The Picture

### Tactical

The classic ADR is built and committed: `gz adr new`, `revise`, `approve`, `retire` and `show`, the ledger events `adr_edition_approved` and `adr_retired`, and the resolver reading `ADR-nnnn-<slug>` so a REQ's `decided_by` can name one. Identity (RP-2) is done but for naming its FIXes. Nothing is being built now. Next, on the operator's word: RP-5, the work package, work order and task, with the catalog verbs after admission (setting an ASR's `significant` and `decided_by` among them).

### Operational

The operator stopped the part-by-part renegotiation: build everything into place with plausible tests, and take stock near the end. The order, by repair package: RP-2 identity (done but for its FIXes); RP-6's ADR half (done); RP-5 work package, work order and task; RP-12 the repair path (the FIX); RP-4 the Release Package and the feature package; RP-14 routing and the refusal of new OBPI work at exit; RP-6's charter half; RP-11's close; RP-0's exit acts. Then the stock-take: the heavy checks at the operator's call, the loose ends, one real piece of new work and one real repair, and the return-to-service words. The list's grades now follow the purpose: 46 blocking (36 that serve it, 10 the exit run reads), 119 open.

### Strategic

The operator's exit test, booked 2026-12-21: "if mx exit doesn't emerge with the full replacement ALM taxonomy in place and ready to go, then we've missed the purpose entirely." The purpose now names the ADR in its true purpose, one architecture decision and the catalog's peer, with the ASR a flag on the requirement that forces one; and no OBPI work after the exit.

## Current State Summary

This session (`f3bf64c6-c413-4095-9ade-7d66e25147b4`), after `20261222T005928Z-chat-course-folded-rulings-booked-audit-next.md`:

- Renewed the MX lease on the operator's word (it had lapsed; it now runs to about 2026-12-23T01:01Z).
- Ran the purpose audit, read-only, of all 117 open lines with a second reader asked only where it disagreed: 34 serve the purpose, 83 travel, none stray; 16 blocking lines travelled and 6 due lines served (its table and gap list kept only in the session scratchpad, not committed; the contract's § Rulings of 2026-12-22 carries what it changed).
- Drafted the renegotiated contract and took it part by part until the operator stopped the ceremony. Ruled and recorded in the contract's § Rulings of 2026-12-22 (`acc671828`, `d3b7a6251`): the purpose (the ADR's true purpose, the ASR, no new OBPI work after exit), tests inside a task, the ADR half moved up after identity, the ASR as a flag with two gaps closed, the list's grades following the purpose (5 to due, 5 to blocking, 2 lines split out as blocking), and the instruction to build and take stock near the end.
- `9b9f1fc28` RP-2: the last compose site outside the identity seam; `gz validate --id-seam` reads clean.
- `2060e8cee` RP-6: the classic ADR's events, its ledger module (`gzkit.models.decision_ledger`) and the resolver's reading of `ADR-nnnn-<slug>` and `ADR-nnnn`.
- `10241ccf4` RP-6: the five `gz adr` verbs, the edition store (`gzkit.models.decision`), the classic template, their manpages, runbook entries, coverage rows and feature scenarios (written by a documentation subagent and checked here), and the authoring skills: `gz-adr-create` writes classic ADRs, its legacy procedure lifted to a reference file; `gz-plan`, `gz-design` and `gz-adr-promote` route new decisions to it. The doc-coverage scanner read a helper module's verbs at the root when it sorted before its group's module; fixed, only the five verbs moved, `gz cli audit` 205 of 205.
- `d3b7a6251` the crossover recorded; `ca3d8fdd4` the ledger and insight rows.
- Tests run: the tests written this session and the suites they touch, all passing; lint, ty, complexity ceiling, documents, cli-alignment, distribution and surfaces passing. Not run: the full unit tier, the full Behave run, the docs build.

## Important Context

- Working mode (operator, 2026-12-22): build everything into place with plausible tests; put a question only for a real design choice (the operator stays in design, structure and code); carry open questions to the stock-take near the end. Ask with one concrete example in plain words first (recorded as an improvement insight after an abstract question confused the operator).
- A task runs the tests it writes; every heavier check (full unit tier, Behave, docs build, `gz check`, `gz check --full`) waits for the operator's call; every report says what ran.
- The ADR's ledger is the record: `gz adr approve` and `retire` book first, then write every edition's frontmatter mirror; `--resume` rewrites it. An approval records the edition's commit and its body's SHA-256. The ledger modules sit in `gzkit.models` because the hexagon package map maps no region that may import the ledger yet (as Path 1's catalog store did).
- The refusal of `gz plan create` and `gz adr promote` waits for the exit with the OBPI refusals (this day's ruling over H4's 2026-11-08 timing; named in the contract; the operator may rule otherwise). 45 test modules set up through those verbs.
- A subagent's `gz` calls are refused by the dispatch-stamp guard (RP-12 ruling 17); run `gz` checks from the main session.
- Hooks: the LSP-routing hook blocks greps for symbol-like strings, and repeating the identical command runs it; `--no-verify` and `python3` outside uv are refused.
- Lease runs to about 2026-12-23T01:01Z; renewal on the operator's word through gz-mx.

## Decisions Made

- [operator-ruled] Renew the lapsed MX lease (verbatim: "yes").
- [operator-ruled] Run the purpose audit (verbatim: "yes, run the purpose audit").
- [operator-ruled] Draft the renegotiated contract (verbatim: "yes").
- [operator-ruled] Take the renegotiation part by part (verbatim: "we need to discuss this, part by part").
- [operator-ruled] The purpose (verbatim: "I don't know, we want to not use obpi at all moving forward. We need to return to the true purpose of an ADR. There is also the desire to designate ASRs as well.").
- [operator-ruled] No new OBPI work after the exit (verbatim: "yes, refuse new OBPI work at exit").
- [operator-ruled] A task runs the tests it writes (verbatim: "yes, run the tests you write").
- [operator-ruled] The ADR half moved up after identity (verbatim: "Yes, move it up. I've also said that we need provisions for, and I think you said that we do for an ASR, but she said that's just an additional property that we indicate for a requirement.").
- [operator-ruled] An ASR is a flag on the requirement, its two gaps closed (verbatim: "flag on the requirement is enough, close those two gaps").
- [operator-ruled] The list's grades follow the purpose in one commit, with the design-acceptance edge split out (verbatim: "yes").
- [operator-ruled] Build, not ceremony (verbatim: "This feels like we're making this complicated. Just plan on putting everything into place, writing plausible tests for it, and then we take stock near to the end when it's time to stop maintenance and move on, right? We're putting a lot of formality and ceremony into, while we're in the dry dock, just get in there with the tools and make all the fixes. It's really not this complicated. I know a lot of things can't be tested. We might have to all get it in place first and then start testing it.").
- [operator-ruled] The chat session's addendum, Part A, confirmed and booked, and identity started (verbatim: "yes, they're my words — book them and start identity"): the rulings record stays as an audit surface, recommendations stay, and a new-model pass becomes a chore, each carried to the stock-take.
- [operator-ruled] The ADR half's names: `docs/design/decisions/`, `gz adr new`, `revise`, `approve`, `retire`, `show`, and the events `adr_edition_approved` and `adr_retired` (verbatim: "yes").
- [operator-ruled] Push, write this handoff, and sync (verbatim: "yes push, but create a handoff and git sync").
- [agent-chose] The refusal of new version-shaped ADRs placed at the exit, following this day's ruling over H4; named in the contract for the operator.
- [agent-chose] The verbs's ledger and store modules placed in `gzkit.models`, not new top-level modules, which the hexagon check refuses.
- [agent-chose] The doc-coverage scanner fixed, not the new parser module renamed, so no registrar helper depends on file order.

## Immediate Next Steps

1. On the operator's word, start RP-5: the work package declaring an `outcomes` list (#20 [settled]), the four rungs (#21 [settled]), the catalog verbs after admission (#19 [settled]: edit, move, reopen, withdraw, setting `significant` and `decided_by`, the order-freeze lock, `validated` derived), the `edits` count held (#26 [settled]), what an order binds and a task's parent and order (#49 [settled]), new work by work packages (#18 [settled]), the catalog forward rule fail-closed (#17 [settled]), and the hand-written replacement case (#45 [settled]). Write the `verified` state's writer with it.
2. Then RP-12, the repair path: the FIX (#47 [settled]), one proof path (#48 [settled]), the package close (#50 [settled]), the GHI close on its FIXes (#51 [settled]), the line repair order's close (#52 [settled]), `ENT-` per task (#55 [settled]), `edits` for `revision` (#57 [settled]), and AGENTS.md's defect-fix routing through the repair path.
3. Renew the MX lease before about 2026-12-23T01:01Z if work continues, on the operator's word.
4. Put real design choices to the operator as they arise, one at a time, with a concrete example.

## Pending Work / Open Loops

- Stock-take list (near the end): the 25 + 5 + new `@covers` findings of the catalog and ADR tests; the exit run's form (the full check without the canary sweep); the seven canary findings to GitHub issues; the rulings store (rulings as typed ledger events with proposer and whether the recommendation was taken); the new-model pass chore; CI's renegotiation; the full unit tier rerun against the 11 failures at HEAD; the docs build; the work-structure draft; the eight skills past review age.
- Gaps the audit found that join package scopes: the Release Package store and work selection (RP-4), the `verified` writer (RP-5), the completion hook's self-close exception (RP-14), AGENTS.md's defect-fix routing (RP-12); travelling: the backlog board, the deferred-finding door, the rails.
- The refusal of new OBPI work and of new version-shaped ADRs at exit (RP-14), with the 45 test modules that set up through `gz plan create` and `gz adr promote`.
- Carried: RP-11's hand-written replacement case (#45 [settled]), the parked `stash@{0}`, the capability writer's review leftovers, 40 overdue chores.

## Verification Checklist

- `git rev-list --left-right --count origin/main...HEAD` reads `0 0` after the sync.
- `uv run gz handoff resume` reports 46 blocking and 119 open contract lines.
- `uv run gz cli audit` exits 0 with 205 of 205 commands covered.
- `uv run -m unittest tests.commands.test_adr_decision tests.test_decision_ledger tests.test_doc_coverage` passes.
- `uv run -m behave features/adr_decision.feature` passes its 6 scenarios.
- `uv run gz adr --help` lists new, revise, approve, retire and show.

## Evidence / Artifacts

- `docs/governance/harbor-pilotage-candidate-2026-10-15.md` (§ Rulings of 2026-12-22; § List of discrepancies)
- `docs/governance/harbor-classic-adr-change-order.md`
- `src/gzkit/commands/adr_decision.py`, `src/gzkit/cli/parser_adr_decision.py`
- `src/gzkit/models/decision.py`, `src/gzkit/models/decision_ledger.py`
- `src/gzkit/core/id_resolver.py`, `src/gzkit/core/domain/identifiers.py`, `src/gzkit/events.py`
- `src/gzkit/doc_coverage/scanner.py`
- `src/gzkit/templates/decision.md`
- `.gzkit/skills/gz-adr-create/SKILL.md`, `.gzkit/skills/gz-adr-create/references/legacy-version-shaped-adr.md`
- `docs/user/manpages/adr-new.md`, `docs/user/manpages/adr-approve.md`, `docs/user/manpages/adr-revise.md`, `docs/user/manpages/adr-retire.md`, `docs/user/manpages/adr-show.md`
- `features/adr_decision.feature`
- `tests/commands/test_adr_decision.py`, `tests/test_decision_ledger.py`
- `.gzkit/ledger.jsonl`, `.gzkit/insights/agent-insights.jsonl`

## Shift Turnover

Composed from the ledger as it stood at 2026-12-22T07:49:45+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

3270 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
