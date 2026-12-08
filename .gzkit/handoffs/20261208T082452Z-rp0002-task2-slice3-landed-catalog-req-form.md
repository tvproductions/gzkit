---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-08T08:24:52Z'
agent: claude-code
session_id: f94bbe23-8c05-4495-976b-0b069379c003
continues_from: .gzkit/handoffs/20261208T062823Z-deps-ty13-airlock-wrap-ghi1437-harness-audit-ghi1280-closed.md
---

## The Picture

### Tactical

Now: RP-0002 task 2 is complete; slice 3 landed as 17e709a54, moving the catalog REQ from REQ-<n> to ReqRecordId's REQ-nnnn-<slug> for both specializations, with gz wp req new taking a required --slug. Changed: one operator ruling at the slice's opening (the repair REQ shares the form), the old seam helpers retired, every reader, both catalog schemas, the gz-wp skill, the runbook and 22 manpages on the new form. Next, on the operator's go: RP-0002 task 3, the blind id-seam scanner repaired red-first and widened to the new kinds; or GHI #1437's CliRunner width pin.

### Operational

Out of service since 2026-10-20 at the drydock level (48 days); 113 blocking of 119 open contract lines, unchanged, since the slice rides RP-0002's identifier line, which stays open until tasks 3 to 6, the alias resolution and the minting land. Finding 5's order stands: the identifier kinds (RP-0002: task 1 and all of task 2 landed), then every unit minted, then RP-14's baseline. At risk: the module's domain tests and the new --slug refusal test stand as advisory hexagon findings until RP-0002's FIXes are minted; two guard canaries await review; REQ-nnnn short-form resolution waits on the alias line (#1302).

### Strategic

Did not move beyond the operational line: 1.0 is gzkit governing agent work through ruled records rather than prose, as 20261207T230853Z-rp0002-opened-identifier-module-landed-task2-next.md states. This session closed the last record-id grammar outside the identifier module, so every stored id the catalog and the ledger mint now reads through one rule.

## Current State Summary

Resumed 20261208T062823Z-deps-ty13-airlock-wrap-ghi1437-harness-audit-ghi1280-closed.md (operator: 'proceed with slice 3', booked with gz handoff decide, GHI #1437 set aside). Opening slice 3 found the store's one sequence also holds repair REQs and gz wp req new mints with no slug; the operator ruled A (one form, a required --slug), recorded in the contract's § Rulings of 2026-12-08. The store held no REQ and the ledger booked none, so nothing was migrated. Landed red-first as 17e709a54: tests/test_catalog_req_record_ids.py and the --slug cases in tests/commands/test_wp_req.py failed before the change; a subagent moved 37 test and feature fixture files, and the suite was re-run here. gz check exit 0, gz test OK (7 skipped), gz lint and ty clean, behave work_packages 26 scenarios, gz cli audit 192/192. Session closes with a git-sync.

## Important Context

- REQ_ID_PATTERN in models/catalog.py is ReqRecordId.body(); every catalog-REQ reader (id_resolver, traceability, acceptance_package, catalog_forward) imports it, and CATALOG_REQ_ID_BODY, compose_catalog_req_id and catalog_req_number are gone.
- next_req_id(catalog, booked, slug) mints through ReqRecordId.create and raises ValueError on a refused slug; gz wp req new checks the slug first and refuses with exit 3.
- tests/test_catalog_req_record_ids.py holds both committed schemas (catalog_reqs.json, catalog_work_packages.json) to the model's pattern.
- Bare REQ-<n> left on purpose: brief-local criterion shorthand (gates.py, eval/delta.py, the justify, complexity and reviewer tests) and the dated governance pages, including the requirements model § 13.2 'Today' reading of 2026-12-07.
- SequentialRecordId admits number 0, which RP-0000 needs, so REQ-0000-<slug> parses although § 13.2 says every sequence starts at 0001; minting never yields 0.
- The commit hook books a contract-amendment ledger line after each commit touching the contract; it rides the next sync.

## Decisions Made

- [operator-ruled] Resume of 20261208T062823Z-deps-ty13-airlock-wrap-ghi1437-harness-audit-ghi1280-closed.md, slice 3 next (verbatim: "proceed with slice 3").
- [operator-ruled] The repair REQ in the third slice: both specializations take REQ-nnnn-<slug> in the one sequence and gz wp req new takes a required --slug (verbatim, by selection: "A: One form, --slug (Recommended)").
- [operator-ruled] Write the handoff and git-sync here (verbatim: "handoff & git sync").
- [agent-chose] Left REQ-nnnn short-form resolution out of the slice, as slice 2 left the package and order short forms, for the alias line.
- [agent-chose] Re-observed wp-req-new.md's examples through the CLI in a scratch project; the other manpages took one id mapping, as slice 2 did.
- [agent-chose] Delegated the tests/ and features/ fixture sweep to a subagent and re-ran the whole suite before committing.

## Immediate Next Steps

1. Present this handoff and book the operator's ruling with gz handoff decide.
2. RP-0002 task 3, on the operator's go: finding 1's blind id-seam scanner repaired red-first and widened to the new kinds (the SEAM_MODULES half already landed).
3. GHI #1437, on the operator's go: pin both shared consoles' width in CliRunner during invoke, yielding to hostile_console, and move the ten COLUMNS-patching tests onto the runner.
4. The operator reviews the two canaries owed: identifier-kinds and requirements-catalog-orders (gz canary review).
5. Put to the operator: the harness audit's open findings (prefer-lsp, the advisory hooks whose output may not reach the model, the triage chat-silence guard on Opus 5.5, the orientation's repeated ledger writes) and § 13.2's work package kind work against the store's closed set delivery.

## Pending Work / Open Loops

- RP-0002's identifier line stays open: tasks 3 to 6, alias resolution (RP-n, RO-n, WP-01, ORD-, REQ-nnnn short forms) and the minting remain.
- REQ-0000 is admitted by the shared grammar while § 13.2 starts every sequence at 0001 and § 13.3 holds RP-0000; a canon point for the identifier line's ruling.
- The hexagon findings of the module's tests and the new --slug refusal test stand until RP-0002's FIXes are minted (§ Rulings of 2026-12-07, the identifier module's tests).
- Two guard canaries await operator review beside the 13 already pending.
- The scheduled Dependency currency CI job failure and the full-strength-report CI job remain unexamined from the predecessors.

## Verification Checklist

- uv run gz handoff resume prints 'Contract discrepancy lines: 113 blocking, 119 open'.
- git log --oneline shows 17e709a54 above 48a3228c5.
- uv run -m unittest tests.test_catalog_req_record_ids tests.commands.test_wp_req passes.
- uv run gz test passes; uv run gz cli audit reports 192/192.

## Evidence / Artifacts

- `tests/test_catalog_req_record_ids.py`
- `tests/commands/test_wp_req.py`
- `src/gzkit/models/catalog.py`
- `src/gzkit/req_store.py`
- `src/gzkit/commands/wp_req.py`
- `src/gzkit/cli/parser_wp_req.py`
- `src/gzkit/core/domain/identifiers.py`
- `src/gzkit/schemas/catalog_reqs.json`
- `docs/user/manpages/wp-req-new.md`
- `docs/governance/harbor-pilotage-candidate-2026-10-15.md` (§ Rulings of 2026-12-08)
- Commit 17e709a54.

## Shift Turnover

Composed from the ledger as it stood at 2026-12-08T08:24:52+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

3018 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
