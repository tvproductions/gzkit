---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-07T23:08:53Z'
agent: claude-code
session_id: 8fa565c3-0543-438a-9905-aa0d83b0d65e
continues_from: .gzkit/handoffs/20261207T220545Z-w14-fold-landed-identifier-module-next.md
---

## The Picture

### Tactical

Now: RP-0002 is open and its first task has landed: the identifier module (gzkit/core/domain/identifiers.py), one value object per kind of the requirements model § 13.2, and gz validate --identifier-kinds holding § 13.2's table to it in every per-change gz check. Changed: four rulings at the opening, the board refreshed to 113 of 119, GHI #1436 filed, seven commits. Next: RP-0002's task 2, moving the grammars of models/catalog.py, events.py and core/models.py onto the module, on the operator's go.

### Operational

Out of service since 2026-10-20 at the drydock level (48 days); 113 blocking of 119 open contract lines, unchanged this session because each ruling was carried by an existing line. Finding 5's order: W35's amendment (done), the identifier kinds (RP-0002, under way: task 1 of six landed), then every unit minted, then RP-14's baseline. At risk: the module's 17 domain tests stand without @covers until minting and RP-0012's one proof path for REQ and FIX land, and --hexagon-tests runs at full strength at exit.

### Strategic

Did not move this session beyond the operational line: 1.0 is gzkit governing agent work through ruled records rather than prose, as the predecessor 20261207T220545Z-w14-fold-landed-identifier-module-next.md states. This session put the first code under the one identifier rule and the first module into the hexagon's domain package, and widened the no-sub-id ruling to the taxonomy walk's own numbers.

## Current State Summary

Resumed 20261207T220545Z-w14-fold-landed-identifier-module-next.md (operator: "proceed", booked). Refreshed the gzkit Drydock Board's six datasets from the record (113 of 119; per-order counts summed to the record) and reviewed it. Opened RP-0002 on the operator's go ("go to open rp-0002"). At its opening the ADR identity's owner was ruled (A, 0d9d74bec), the walk's own Wn, Tn and Un numbers were ruled sub-ids under W90 (A, 2d1fbc7a3), the module's design was recorded on RP-0002's page with its witness a gz validate scope (A, a61327c38), and the module's tests were ruled to land without @covers until minting (A, in 1055fd1c8). Task 1 landed as 1055fd1c8: the module, its 22 tests, the --identifier-kinds scope with its negative control, manpage section and registries; gz check exit 0. A broken mkdocs anchor carried for weeks as an untracked insight was filed as GHI #1436 for civil rule. The session closes with a git-sync.

## Important Context

- The seal of 2026-12-06 binds: a finding blocks only if it makes an exit condition or a planned order's own witness read false; otherwise it is a GitHub issue for civil rule, never a new line. Each ruling this session was placed in an existing line; none added one.
- W90 now forbids coining any number: a contract § Rulings entry this session is an unnumbered bold-titled paragraph, cited as '§ Rulings of 2026-12-07, <title>'. Do not write 'item 17' or a new W-number.
- The identifier module lives in core/domain, a hexagon region: it may import the kernel, Pydantic and stdlib only, and its tests are hexagon tests (no mocks, given/when/then labels, @covers).
- The id-seam scanner passed the new module's literal patterns; that is finding 1's blind scanner (task 3), and identifiers.py belongs in id_seam.SEAM_MODULES then.
- No TAG-, ENT-, DSC-, ORD-, D-, FIX-, WO-, RTS-, FP- or GZ- id is held in the ledger or a store; the only stored package id is WP-01-astral-toolchain (store plus 14 ledger events, alias RO-9), which becomes RP-0009-astral-toolchain at minting; the store reader alone tolerates it until then.
- Do not use git stash to compare before and after: untracked files never leave the tree, so the comparison is void (this session's lesson; nothing was lost).
- A new gz validate scope touches the parser, validate_cmd, commands/quality.py, quality.py, qc_binding.py, the QC negative-control table, entrypoints, exemptions and populations, check_scope_membership.json, check_step_concurrency.json, the registry parity test and the manpage; 1055fd1c8 is the worked example.

## Decisions Made

- [operator-ruled] Resume of 20261207T220545Z-w14-fold-landed-identifier-module-next.md (verbatim: "proceed").
- [operator-ruled] Open RP-0002 (verbatim: "go to open rp-0002").
- [operator-ruled] The ADR identity's owner at RP-0002's opening: RP-0002's identifier module parses and orders ADR-nnnn-<slug>, its short form and the edition ADR-nnnn-nnn; RP-0006 keeps the identity crossover; held ruling H2 narrows (verbatim: "A").
- [operator-ruled] The taxonomy walk's own Wn, Tn and Un numbers are sub-ids under W90, listed in the requirements model § 13.3 and carried by RP-0's existing sub-id line (verbatim: "A (get rid of these ad hoc vibisms)").
- [operator-ruled] File the dead mkdocs anchor in arb-middleware.md as a GitHub issue through ghi-author (verbatim: "yes"); filed as #1436.
- [operator-ruled] The § 13.2 table's witness is a gz validate scope in the per-change gz check, not a unit test (verbatim: "A").
- [operator-ruled] The identifier module's hexagon tests land red-first without @covers, carried by RP-0002's identifier line until they name RP-0002's FIXes (verbatim: "A").
- [operator-ruled] Sync and write a handoff here (verbatim: "sync and write a handoff here").
- [agent-chose] Placed Tn in § 13.3's open-point row and Un in its finding row rather than all three in the decision row as first put, each by what it named; told the operator.
- [agent-chose] Named the classes <Kind>RecordId (and DispatchId, AdrEdition) so no new class shares a name with the legacy AdrId, ReqId and TaskId in core/models.py.
- [agent-chose] Declared the identifier-kinds claim EXEMPTS_NONE and POPULATION_NONE: no input admits a drift, and a dropped row fails the kind-list comparison.

## Immediate Next Steps

1. Present this handoff and book the operator's ruling with gz handoff decide.
2. Review the gzkit Drydock Board with the operator; its datasets were refreshed 2026-12-07 22:17 UTC and the counts have not moved since.
3. RP-0002 task 2, on the operator's go: models/catalog.py and events.py read their grammars from gzkit/core/domain/identifiers.py, the legacy bodies of core/models.py move into the module with core/models.py re-exporting them, TAG, ENT, DSC, WP and ORD move to § 13.2's minimum widths, and the store reader alone tolerates WP-01-astral-toolchain until minting.
4. RP-0002 task 3: finding 1's blind id-seam scanner repaired red-first, widened to the new kinds, with identifiers.py added to the seam's own modules.
5. RP-0002 tasks 4 to 6: finding 2's readers onto parent_of with the spelling fallback counted; old names resolving (#1302), the half needing minted records landing with the minting; the term half of the one-home witness.

## Pending Work / Open Loops

- RP-0002's five blocking lines stay open; task 1 advanced the identifier line, which clears only with the remaining tasks and minting.
- The 17 --hexagon-tests findings on tests/core/domain/test_identifiers.py stand by ruling until @covers can name RP-0002's FIXes.
- --hexagon-tests also reported 576 findings outside its baseline that predate this session; their tracking was not traced this session.
- The scheduled Dependency currency CI job failed 2026-12-07: gz-mindload 0.1.0 behind 0.1.1 with no hold; untracked.
- GHI #1436 (dead mkdocs anchor) open for civil rule.
- The MX lease was renewed 2026-12-07 20:28 UTC for 24h; renew on the operator's word if work runs past it.
- 13 guard canaries await operator review; 39 chores are overdue.

## Verification Checklist

- uv run gz handoff resume prints 'Contract discrepancy lines: 113 blocking, 119 open'.
- uv run gz validate --identifier-kinds exits 0.
- uv run -m unittest tests.core.domain.test_identifiers tests.governance.test_identifier_kinds_audit passes 22 tests.
- uv run gz cli audit reports 192/192.
- git log --oneline -8 shows 1055fd1c8, a61327c38, 2d1fbc7a3 and 0d9d74bec.

## Evidence / Artifacts

- `src/gzkit/core/domain/identifiers.py`
- `src/gzkit/governance/trust_audits/identifier_kinds.py`
- `tests/core/domain/test_identifiers.py`
- `tests/governance/test_identifier_kinds_audit.py`
- `docs/governance/harbor-ro2-identity-seam.md` (§ The identifier module's design)
- `docs/governance/harbor-pilotage-candidate-2026-10-15.md` (§ Rulings of 2026-12-07: RP-0002's opening, the walk's own numbers, the identifier module's tests)
- `docs/governance/ieee/requirements-model.md` (§ 13.3 rows)
- `docs/user/manpages/validate.md` (--identifier-kinds)
- Commits 0d9d74bec, 2d1fbc7a3, a61327c38, 1055fd1c8; GHI #1436.

## Shift Turnover

Composed from the ledger as it stood at 2026-12-07T23:08:53+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

3003 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
