<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# RO-0004: fifth requirement and revised change order (draft, 2026-12-23)

**Draft for the operator. Nothing here is written to the catalog, booked or applied.** It carries the operator's direction of 2026-12-23: *"Yes, line 3083 belongs in `RO-0004`."*

## The fifth repair requirement

**Slug:** `catalog-resume-refuses-altered` (the next id is expected to be `REQ-0023`). **Kind:** `BEHAVIOR`. **Held on:** `RP-0005-work-packages`. **Answers:** #1455.

**Statement.** Every stored outcome and catalog requirement is read against its last booked form: its admission, as changed since by the catalog's own verbs. When a store write failed and the record was then written by hand in another form, `gz validate --catalog` names the record, and `gz catalog admit --resume` and `gz catalog req --resume` refuse and write nothing. A record changed through a catalog verb is never reported, and every catalog writer stays usable. Rationale: a resume restores what was admitted, so it must never report a hand-written substitute as finished.

| # | State or input | Required outcome | Evidence |
|---|---|---|---|
| 1 | A catalog requirement whose admission is booked and whose store write failed, its id then written by hand in another form | `gz validate --catalog` fails, naming the record and each field that differs | a unit test on a temporary catalog and ledger, in `tests/commands/test_catalog_admit.py` |
| 2 | The same record, then `gz catalog admit --resume` on its outcome | Refused, naming the record and the fields; the ledger and every catalog file are byte for byte as before | a unit test on a temporary catalog and ledger, in `tests/commands/test_catalog_admit.py` |
| 3 | The same record, then `gz catalog req --resume` on it, whether it was admitted with its outcome or by itself | Refused, naming the record and the fields; the ledger and every catalog file are byte for byte as before | a unit test on a temporary catalog and ledger, in `tests/commands/test_catalog_req.py` |
| 4 | An outcome record written by hand in another form after its own store write failed | The same finding and the same refusal by `gz catalog admit --resume` | a unit test on a temporary catalog and ledger, in `tests/commands/test_catalog_admit.py` |
| 5 | The same requirement in its admitted form, then edited through the catalog's edit verb | `gz validate --catalog` reports nothing for it; both resume commands report the admission finished; admitting an outcome, admitting a requirement and a further edit are each accepted | a unit test on a temporary catalog and ledger, in `tests/commands/test_catalog_edit.py` |
| 6 | A record changed by another verb's own write: `specification` by `gz catalog approve`, `retired` by the withdraw verb | No finding, and no writer or resume is refused because of it | a unit test on a temporary catalog and ledger, in `tests/commands/test_catalog_withdraw.py` |
| 7 | A record missing from the store: one never edited, and one edited through the verb and then deleted by hand | The resume restores the first exactly as admitted and the second in its last booked form; nothing is booked | a unit test on a temporary catalog and ledger, in `tests/commands/test_catalog_req.py` |
| 8 | An edit or a withdrawal that is booked and whose store write then failed | `gz validate --catalog` names it, and the same verb's `--resume` writes the booked form without booking again | a unit test on a temporary catalog and ledger, in `tests/commands/test_catalog_edit.py` |

**Negative case:** 1 to 4. **Positive case:** 5. These are the two tests contract line 3083 asks for.

**Three criteria are the agent's additions:**

- **6** closes a hole in `REQ-0019`, whose criterion 7 compares a record with its start plus its *edits*. An approval writes `specification` and a withdrawal writes `retired`, and neither is an edit, so read literally it would report both.
- **7** keeps the resume from undoing an edit. Today it restores the admitted record, so a record deleted after an edit would come back without it.
- **8** gives an interrupted edit a way to finish. The verbs book before they write, and no criterion says how a failed write is completed; without one, the check would block every writer.

**How this fits what is already recorded.** `REQ-0019` to `REQ-0022` stay as written. The order's purpose and #1455's text say four requirements, and no verb edits an order; its freeze would name all five, and a comment on #1455 would record the fifth.

## The revised change order

`gz wp change RP-0005-work-packages --rung change_order --attestor g0 --work-stopped`, with the operator's words verbatim and one `--module` per path.

- **Change:** "Add the paths RO-0004-catalog-verbs-after-entry needs for REQ-0019 to REQ-0022 and for the fifth requirement, catalog-resume-refuses-altered (GHI #1455). Its freeze binds all five."
- **Superseded:** "The footprint without them."

**The six paths added by this revision,** all serving the fifth requirement:

- `src/gzkit/commands/catalog_intake.py`
- `src/gzkit/commands/catalog_req.py`
- `docs/user/manpages/catalog-admit.md`
- `docs/user/manpages/catalog-req.md`
- `tests/commands/test_catalog_admit.py`
- `tests/commands/test_catalog_req.py`

**The 48 paths proposed before, unchanged:**

- `src/gzkit/cli/parser_catalog.py`
- `src/gzkit/cli/parser_handler_manifest.py`
- `src/gzkit/commands/catalog_lifecycle.py`
- `src/gzkit/commands/wp_req.py`
- `src/gzkit/commands/wp_order.py`
- `src/gzkit/models/catalog_store.py`
- `src/gzkit/order_ledger.py`
- `src/gzkit/work_package_run.py`
- `src/gzkit/ledger_producer_probe.py`
- `src/gzkit/ledger_producer_probe_errors.py`
- `src/gzkit/ontology/corpus.py`
- `src/gzkit/schemas/ledger.json`
- `src/gzkit/governance/trust_audits/catalog.py`
- `src/gzkit/governance/trust_audits/_qc_negative_controls.py`
- `src/gzkit/governance/trust_audits/_qc_nc_entrypoints.py`
- `src/gzkit/governance/trust_audits/_qc_claim_exemptions.py`
- `src/gzkit/governance/trust_audits/_qc_claim_populations.py`
- `data/guard_canaries.json`
- `config/doc-coverage.json`
- `.gzkit/skills/gz-catalog/`
- `src/gzkit/skills/gz-catalog/`
- `src/gzkit/skills/gz-wp/`
- `src/gzkit/canonical_history.json`
- `features/catalog.feature`
- `docs/user/runbook.md`
- `docs/governance/governance_runbook.md`
- `docs/user/manpages/index.md`
- `docs/user/manpages/validate.md`
- `docs/user/manpages/catalog-transition.md`
- `docs/user/manpages/catalog-approve.md`
- `docs/user/manpages/wp-req-new.md`
- `docs/user/manpages/wp-dispatch.md`
- `docs/user/manpages/wp-unblock.md`
- `docs/user/manpages/wp-order-freeze.md`
- `docs/governance/harbor-pilotage-candidate-2026-10-15.md`
- `tests/governance/test_catalog.py`
- `tests/governance/test_catalog_edges.py`
- `tests/test_catalog_admission_ledger.py`
- `tests/test_catalog_ledger.py`
- `tests/test_ledger_producer_probe.py`
- `tests/test_schemas.py`
- `tests/test_work_package_run.py`
- `tests/test_order_run.py`
- `tests/commands/test_wp_run.py`
- `tests/commands/test_wp_req.py`
- `tests/commands/test_wp_order.py`
- `tests/commands/test_catalog_transition.py`
- `tests/cli/test_attestor_default.py`

The 20 paths already declared stay. The new files (three manpages, the verbs' module, `test_catalog_edit.py`, `test_catalog_reopen.py`, `test_catalog_withdraw.py`) cannot be declared until they exist, so a second change order adds them, as `RP-0012` did.

## A8: the eleven existing repair requirements

All eleven match their first commits, so none has drifted since. What each held between being written and being committed is unresolved for all eleven, and none has a creation row on the ledger. A record whose start cannot be substantiated comes to the operator and is not booked.
