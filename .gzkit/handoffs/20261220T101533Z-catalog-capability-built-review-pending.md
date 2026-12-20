---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-20T10:15:33Z'
agent: claude-code
session_id: 8749aed0-ec81-48ad-8f19-b84f539d3b63
continues_from: .gzkit/handoffs/20261219T114305Z-outcome-names-landed-canary-rebind-held.md
---

## The Picture

### Tactical

gz catalog capability, RP-11's capability writer, is built and tested but uncommitted, its independent review not yet run. Next: the operator confirms the disposition of its five new hexagon-held tests (Option A proposed), then the sized review, the commit and the sync.

### Operational

Step 1 (catalog outcome and REQ with the verb that admits them) is three prerequisites in: the outcome record and names, the REQ's significance (d438932c9), and the capability writer pending commit. Remaining: gz catalog admit with the queued writer, then the § 13.6 approval event, which needs a name ruled. Then the Operator Addendum outcome is admitted on the operator's word and its work package starts (Mandate item 9). In the way: the pending disposition and review, 18 unreviewed canaries, GHI #1448, and the skills past review age.

### Strategic

Unchanged since 20261219T114305Z-outcome-names-landed-canary-rebind-held.md: the replacement ALM framework (catalog, work, repair, release) replaces ADR plus OBPI, and ADRs return to recording the decisions architecturally significant requirements force, now carried on the catalog REQ by `significant` and `decided_by`. This session adds one outcome to the drydock by accepted departure, the Operator Addendum.

## Current State Summary

Step 1 of the drydock's order of work, RP-11's admission prerequisites, advanced by three commits and one built, uncommitted verb.

Landed and pushed:
- `0d24c4c2c`, `410e4a063`, `0c84de504`: the Operator Addendum design held as `docs/design/briefs/SPEC-operator-addendum.md`; the contract amended (§ Mandate item 9) to deliver that one outcome in this drydock as an accepted departure from "does not populate them"; the spec's route moved to the drydock, the 2026-12-19 hold kept as Route history.
- `3b9e28564`: the independent review of `8aba472f8` (OUT- id names) found the conversion correct with three proof gaps; F1 to F3 closed (each mutant now killed), and `gz wp new` now shows the resolved outcome as `OUT-… (code)` (F4, operator "A").
- `1bcc9b81b`: sync; the committed ledger now witnesses the operator's re-review of canaries requirements-catalog-edges (`1c2557cf`) and requirements-catalog-bdd (`bd556a2d`).
- `d438932c9`: RP-11's first prerequisite, a catalog REQ's `significant: bool` and `decided_by: ADR id | null`, reviewed independently (sound, its two gaps closed before commit).

Built and tested, NOT committed, independent review NOT yet run: `gz catalog capability`, RP-11's capability writer. Its task files are staged in the index; the last fixture fix in `tests/commands/test_catalog_capability.py` is unstaged (status AM). The commit waits on the operator's ruling on the five new hexagon-held tests (Immediate Next Steps 1) and on the review.

## Important Context

- `gz catalog capability --family <FAM> --name "<name>" --scope "<sentence>" [--json]` writes one record to `data/catalog/capabilities.json`. The code is minted, the family's code and next number, a retired code counted so none is reused. A family the legend does not hold exits 1; a refused record or an already-broken store exits 3; each writes nothing. No ledger event is booked. The store logic sits in `src/gzkit/commands/catalog.py` (a new top-level module would be a new unmapped-module finding); `capability_breaches` in `src/gzkit/governance/trust_audits/catalog.py` composes the guarded `_duplicates` and `_parentage_findings` without changing them, so no canary binding moved.
- The five new tests in `tests/commands/test_catalog_capability.py` sit in a hexagon-held module and each carries a `@covers` finding (no REQ can be admitted yet); given/when/then labels are present. Measured: hexagon findings 796 at HEAD, 801 with the change, the five being exactly these.
- The untracked `docs/governance/work-structure-draft.md` references `gz catalog admit` and `gz catalog edit`, so it fails four repository tests (cli-alignment and skill-alignment families). It failed the same tests before the change, for an unregistered `catalog`. Never stage it: sync with `uv run gz git-sync --apply --no-auto-add`.
- The full unit tier fails 7 tests and errors 148 at HEAD, the same set with only this change applied (compared in a clean worktree); none is the change's.
- Subagent sizing: the `quality-reviewer` agent's `maxTurns: 15` (`.claude/agents/quality-reviewer.md`) ran out on a six-file brief; the operator ruled "C for now", so size review briefs to the cap or use an uncapped reviewer in a worktree given the change as a patch.
- One question at a time, two or three options, one recommendation; handle routine decisions in-session and stop on a structural ruling.

## Decisions Made

- [operator-ruled] The Operator Addendum is delivered in this drydock by contract amendment as one outcome, an accepted departure (verbatim: "Choose A. Amend the contract for this one outcome and record the specific departure from the drydock’s “does not populate” rule. Keep my earlier hold in the spec’s history. Bring forward the RP-11 work needed to admit the outcome, then return to me for admission before starting the addendum package. Keep the event-type and CLI rulings separate. This amendment does not change the rest of drydock’s mandate.").
- [operator-ruled] The canary concern, recorded as an insight in the operator's words (verbatim: "What read as vibe coding to me was changing the two canary bindings while leaving my review attribution attached. I hadn’t reviewed the new bindings.").
- [operator-ruled] The canaries were corrected by re-review, not by hand (verbatim: "Choose A. Re-run both canaries on isolated copies.").
- [operator-ruled] gz wp new's confirmation shows the resolved outcome (verbatim: "A. When gz wp new creates an outcome-linked package, show the resolved OUT- ID and its code in the human-readable confirmation. Keep gz wp show and the JSON output contracts as they are.").
- [operator-ruled] The subagent turn cap stays as it is (verbatim: "C for now.").
- [operator-ruled] A catalog REQ's significance and deciding ADR (verbatim: "A. Add significant: bool and decided_by: ADR id | null as required fields on catalog REQs and record them in § 13. Allow a significant REQ with a null decided_by and surface it as an advisory. Reject a deciding ADR on a non-significant REQ, and resolve any supplied ADR through the existing identity seam.").
- [operator-ruled] The next move (verbatim: "Take gz catalog capability as the next bounded move. Handle routine decisions in-session").
- [agent-chose] For gz catalog capability, settled from canon and precedent and recorded in the contract's § Rulings of 2026-12-20: the inputs ruling 7 names, the code minted; no ledger event; its own skill and behave feature as gz wp had; the skill gz-catalog user-invoked, routed in gz-governance and gz-how.

## Immediate Next Steps

1. Put to the operator the five @covers findings on `tests/commands/test_catalog_capability.py` and the proposed disposition, Option A: carry them in `data/hexagon_test_baseline.json`, each authorized in `data/waiver_identity_baseline.json`, as for step 1's earlier tasks (B: leave them out and record a line, so `gz mx exit` fails on them; C: move them, which only dodges the rule). Book the ruling in the contract's rulings.
2. Run the independent review of the uncommitted `gz catalog capability` change, sized to the reviewer: an uncapped reviewer in a worktree, given the staged diff as a patch.
3. Repair the review's findings, apply the ruled disposition, stage the unstaged fixture fix, and commit the task's files with `Task: TASK-rp11-catalog-capability`; then sync with `uv run gz git-sync --apply --no-auto-add`.
4. Report one return to the operator, then take the next RP-11 prerequisite only on their word: `gz catalog admit` with the queued writer. The § 13.6 specification-approval event has no name in canon, so that task opens with a stop for the operator's ruling.
5. After RP-11's admission work, return to the operator to admit the Operator Addendum outcome (contract § Mandate item 9) before its work package starts.

## Pending Work / Open Loops

- The new deciding-ADR check (`decision_findings`) owes its guard canary by the exit (RP-0011's line of 2026-12-20).
- GHI #1448: three catalog canaries (work-packages, orders, repair-reqs) stale since the store kind rename; untouched by this session.
- 18 canaries have no review at their current binding; tracking is still to be put to the operator.
- Defect insight booked 2026-12-20: `docs/user/manpages/validate.md` line 3505 still says the forward rule names an outcome by its code; it is the OUT- id since `8aba472f8`. (The last return wrongly said the line had moved; it has not.)
- Review nits carried: F5 to F9 of the `8aba472f8` review (operator: "Leave F5–F9 out of this move."); N1 to N3 of the significance review.
- `gz skill audit` blocks on skills past review age (gz-chores, gz-context, gz-manage, gz-project, gz-quality, gz-workflow and others), already on the contract's blocking line.
- `.gzkit/ledger.jsonl` and `.gzkit/insights/agent-insights.jsonl` hold unsynced rows (the defect insight, contract amendments, an agent-sync event); the next sync carries them.
- The Operator Addendum's event-type and CLI rulings stay deferred until its package reaches them.

## Verification Checklist

- `uv run -m unittest tests.commands.test_catalog_capability` (5 pass) and `uv run -m behave features/catalog.feature` (3 scenarios pass).
- `uv run gz lint`, `uv run gz cli audit`, and `uv run gz validate --surfaces --distribution --skill-alignment --catalog --hexagon-dependencies` (each passed this session).
- `uv run gz validate --hexagon-tests`: the five @covers findings on the new tests appear, advisory under the drydock; nothing else of this change.
- `git status --short`: the task's files staged, the test file AM, the draft untracked and never staged.
- Canary bindings unmoved: recompute with `gzkit.guard_canary.binding_hash` for the `requirements-catalog*` claims.
- Mutants: five verb mutants (minting skipping retired codes, legend check removed, store pre-check removed, header dropped on write, record unvalidated) were each killed, conclusively, by their nominated test.

## Evidence / Artifacts

- `src/gzkit/commands/catalog.py`, `src/gzkit/cli/parser_catalog.py`, `tests/commands/test_catalog_capability.py`, `features/catalog.feature` (new, uncommitted)
- `docs/user/manpages/catalog-capability.md`, `docs/user/skills/gz-catalog.md`, `.gzkit/skills/gz-catalog/SKILL.md` (new, uncommitted)
- `docs/governance/harbor-ro11-intake.md` (§ Mode Contract) and `docs/governance/harbor-pilotage-candidate-2026-10-15.md` (§ Rulings of 2026-12-20)
- `docs/design/briefs/SPEC-operator-addendum.md`
- `docs/governance/ieee/requirements-model.md` (§ 13.1, a catalog REQ's significance)
- `src/gzkit/governance/trust_audits/catalog_edges.py` (`decision_findings`, `undecided_asrs`)
- `src/gzkit/models/catalog.py`, `src/gzkit/schemas/catalog_reqs.json`

## Shift Turnover

Composed from the ledger as it stood at 2026-12-20T10:15:33+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

3219 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
