---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-09T00:58:28Z'
agent: claude-code
session_id: 794cf783-f407-4ab2-b80e-e80b51976294
continues_from:
- .gzkit/handoffs/20261208T105247Z-rp0002-old-names-landed-ghi1302-closed.md
- .gzkit/handoffs/20261208T105334Z-session-exit-bookmark.md
---

## The Picture

### Tactical

Now: the term half of RP-0002's one-home witness landed (f5e6ad11d): gz validate --one-home-terms refuses a units-of-work term or id grammar defined outside the requirements model, 17 existing definitions held by a shrink-only baseline, its line cleared, and a new RP-12 line for the glossary's half. Next, on the operator's go: who drains the 17 held definitions, then the minting.

### Operational

Out of service since 2026-10-20 at the drydock level (49 days); 110 blocking of 116 open contract lines, unchanged in count (the term-half line cleared, the glossary line added under RP-12). Finding 5's order stands: the identifier kinds (RP-0002: the minting remains), then every unit minted, then RP-14's baseline. At risk: the 17 held definitions have no owning package, and the canaries still await review.

### Strategic

Did not move beyond the operational line: 1.0 is gzkit governing agent work through ruled records rather than prose, as 20261207T230853Z-rp0002-opened-identifier-module-landed-task2-next.md states. This session made the taxonomy's one home enforceable: a units-of-work word now has one defining place, and a second home fails the per-change gate.

## Current State Summary

RP-0002's term half of the one-home witness landed in f5e6ad11d and its contract line cleared.

- gz validate --one-home-terms, in the per-change gz check, reads the requirements model § 13 on every run: each level and record of § 13.1's level table, each retired name of § 13.5 whose successor is one of them (tranche, task card), and each kind of § 13.2 through the identifier-kinds scope's reader. It refuses a definition of one outside the model in three Markdown shapes (table row, bold lead, glossary heading); one linking requirements-model.md#13 is a pointer.
- It reads the live text by the prose fences' convention (live_files, the ISO-date and harbor- marker, proofs, archive, sources, raw) and skips the record stores docs/rnd, docs/design/adr, docs/releases, the self-declared dated records and the whole requirements model.
- 17 definitions in 15 live files are held by the shrink-only data/one_home_terms_baseline.json, registered in data/waiver_ratchet_registry.json with identities seeded in data/waiver_identity_baseline.json.
- Negative controls: one-home-terms plants each of 26 members (§ 13.1 levels and records, § 13.2 forms, read by its own parser in _qc_nc_one_home.py) and is caught at each; removing order from the vocabulary fails it as FACADE. one-home-terms-baselined proves a held definition passes.
- Contract: the term-half line cleared; a new open line under RP-12 (blocks return to service) for the project glossary's half; § Rulings of 2026-12-08 carries the term half's definitions. The manpage's --identifier-kinds step name corrected to Identifier kinds.
- Gates at f5e6ad11d: gz check exit 0, gz lint and ty clean, the new tests and the registry parity test pass. Pushed by gz git-sync after this handoff.

## Important Context

- The vocabulary is derived from § 13 text, never listed in code: a ruling that changes § 13.1, § 13.5 or § 13.2 changes what the scope refuses. The retired-term rule keeps a § 13.5 name only when its successor ends with a § 13.1 record (register -> the work package log is excluded on purpose).
- The agent chose to exempt the whole requirements model, not only § 13, because § 13.1 adopts § 12's level table as canon and § 13 governs the model's other sections (W14). The contract line literally says § 13; the operator has not ruled on that reading.
- The negative control's population and fixture read the live model from the working directory (as the hook-type population does), so the controls are gzkit-tree controls, like identifier-kinds.
- The baseline is keyed by file and term with a site count; a dead or lowered row fails, so draining a site means editing the row and the registry's baseline_count together.
- The orientation still reports the MX session lease expired (57346836); renewing it is the operator's word through gz-mx.

## Decisions Made

- [operator-ruled] Resume of 20261208T105247Z-rp0002-old-names-landed-ghi1302-closed.md, step 2 (verbatim: "go ahead with step 2").
- [operator-ruled] The term half's definitions: three fixed Markdown shapes over the live text, a § 13 link a pointer, today's sites in a shrink-only baseline, a gz validate scope in the per-change gz check, after asking "why not C?" (verbatim: "A").
- [operator-ruled] The project glossary's half is an open line under RP-12, graded blocks return to service (verbatim, by selection: "Open line, blocks (Recommended)").
- [operator-ruled] Push with gz git-sync and write a fresh handoff (verbatim: "yes").
- [agent-chose] Named the scope one-home-terms after the contract's phrase, and wired it exactly as identifier-kinds was (1055fd1c8) plus an admit-half control as identity-seam has.
- [agent-chose] Exempted the whole requirements model as the home rather than § 13 alone; put to the operator as an open point.
- [agent-chose] Split _shape into three helpers to meet the cognitive ceiling, and routed the control's fixture through registries.registry_path after the config-registry scope flagged a data/ literal.

## Immediate Next Steps

1. Present this handoff and book the operator's ruling with gz handoff decide.
2. Put to the operator who drains the 17 held definitions in data/one_home_terms_baseline.json (each linked to § 13, reworded, or moved into § 13 by ruling), and whether the requirements model's sections outside § 13 should be read rather than exempt.
3. RP-0002's remaining identifier line, on the operator's go: the minting (§ 13.3), after which the module's tests name RP-0002's FIXes with @covers.
4. GHI #1437, on the operator's go: pin both shared consoles' width in CliRunner during invoke, yielding to hostile_console, and move the ten COLUMNS-patching tests onto the runner.
5. The operator reviews the canaries owed, identifier-kinds and requirements-catalog-orders among them, and the new one-home-terms pair (gz canary review).

## Pending Work / Open Loops

- RP-0002's identifier line stays open: the minting and the module's tests naming RP-0002's FIXes.
- The 17 held definitions have no owning package beyond the baseline; among them docs/examples/index.md (Task as an OBPI leaf), docs/governance/storage-tiers.md (the legacy TASK grammar), docs/governance/GovZero/command-doctrine.md (Order in the command sense), docs/user/runbook.md (Work packages).
- RP-12's new open line: the glossary's units-of-work entries held to § 13 when O8 builds data/glossary.json.
- Carried from the predecessor: help prose citing drydock packages and gz wp order new --alias retire at the minting; RP-0005's re-identification of WP-01-astral-toolchain; the hexagon-region tests standing as advisory findings; § 13.2's work package kind against the store's closed set and the number-0 canon point; the scheduled Dependency currency and full-strength-report CI jobs unexamined.
- The MX session lease is expired; renewal or exit is the operator's word through gz-mx.

## Verification Checklist

- uv run gz validate --one-home-terms (exit 0)
- uv run -m unittest tests.governance.test_one_home_terms_audit tests.cli.test_validate_registry_parity
- uv run gz validate --waiver-ratchet --config-registry --population-controls --exemption-controls
- uv run gz check
- git rev-list --left-right --count origin/main...HEAD (0 0 after git-sync)

## Evidence / Artifacts

- `src/gzkit/governance/trust_audits/one_home_terms.py`
- `src/gzkit/governance/trust_audits/_qc_nc_one_home.py`
- `tests/governance/test_one_home_terms_audit.py`
- `data/one_home_terms_baseline.json`
- `docs/user/manpages/validate.md`
- `docs/governance/harbor-pilotage-candidate-2026-10-15.md`
- `docs/governance/harbor-ro2-identity-seam.md`
- Commit f5e6ad11d (Task: TASK-rp0002-one-home-terms)

## Shift Turnover

Composed from the ledger as it stood at 2026-12-09T00:58:28+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

3032 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
