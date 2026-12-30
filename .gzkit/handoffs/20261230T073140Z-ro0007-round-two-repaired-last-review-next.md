---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-30T07:31:40Z'
agent: claude-code
session_id: b36ab121-f86d-4471-82e9-79d0fa617693
continues_from: .gzkit/handoffs/20261229T230158Z-step2-inspected-awaits-gate5-fingerprint-next.md
---

## The Picture

### Tactical

Step 2b's replacement order, RO-0007, is built and its second review is repaired. Next are the tests those repairs owe, new proofs, the third and last review, and Gate 5.

### Operational

Eight steps, then exit work, the sea trial, acceptance preparation, the operator's approval and the exit. 42 contract lines and 4 ledger lines block. Step 2 is done and step 2b is nearly so; step 3, the four commands, follows. The operator wants to be out within a week of 2026-12-29.

### Strategic

gzkit moves from preventing agent mistakes to correcting them afterwards with deterministic tools. The fingerprint check is the first of them: a catalog change made outside gz is noticed, traced to its maker and handed back. The operator wants causes fixed, never good enough.

## Current State Summary

Step 2 (RO-0005) closed at Gate 5 on "approve". Step 2b was built as RO-0006, whose reviews kept finding cases in the same two places; the operator chose to replace it, and it closed at Gate 5 as a redirect, replaced and not delivered. RO-0007-fingerprints-one-way replaces it: requirements REQ-0034@3, REQ-0035@8 and REQ-0036@9, frozen and commenced. It is built, and two of its three closing reviews are used. Round two's findings are repaired and committed in 9ad3a3382, with lint, types, the complexity ceiling and about 1,600 surrounding tests passing. They are not yet proved again, and their own tests are partly owed.

## Important Context

The design in one paragraph. Every gz write of the six catalog files goes through save_file in src/gzkit/models/catalog_store.py, which books catalog_file_saving before the file (each field's fingerprint as found and as it will be, and the records created) and catalog_file_saved after it. The check in src/gzkit/governance/trust_audits/catalog.py compares the files with those rows alone. The tracer places commits against a field's last clean save by that save's own ledger row in the commit, and by dates only where no row says; what neither settles is listed as unknown. Commands that rewrite a catalog file hold catalog_lock (.gzkit/cache) and write only the fields they set.

Rework bound: REQ-0035 and REQ-0036 have used their two reworks, and round three is the last review. A new finding goes to a fresh agent and then the operator, never to another patch. `gz wp dispatch` refuses past the bound: check its answer before editing. A recorded finding is never rewritten, so a reviewer must give a new finding a new id. The Claude Code shell is zsh; the safety check refuses its array shorthand, so write plain commands.

DO IT RIGHT is back on the drydock page, with a rule never to recommend living with a defect because it is rare.

## Decisions Made

- [operator-ruled] Step 2, RO-0005, is approved at Gate 5 (verbatim: "approve").
- [operator-ruled] The outside-change check covers the six catalog files gz writes, and leaves out families, externals and delivery events (verbatim: "A").
- [operator-ruled] A commit's session is recorded on the ledger and never in its message (verbatim: "A").
- [operator-ruled] The check says when it cannot tell and never guesses (verbatim: "b").
- [operator-ruled] The package's file list takes the acceptance test fixture and the 14 files listed for step 2b (verbatim: "yes, fix, fix, fix, fix. stop screwing around. Is the intent not clear here?").
- [operator-ruled] RO-0006 is replaced by a new order with reworded requirements, and DO IT RIGHT returns to the instructions (verbatim: "B - DO IT RIGHT!!!").
- [agent-chose] Three lines of the old DO IT RIGHT stay out: failing test first, which this page rules out for an order; defect routing, whose section this page lacks; and pasting command output. The operator was told and has not objected.
- [agent-chose] The check takes no lock: it reads Git's head, the ledger and the files until two readings agree, so it writes nothing.

## Immediate Next Steps

1. Write the tests round two's repairs still owe, in tests/commands/test_catalog_fingerprint.py: an editor's save just before the file is replaced is kept (REQ-0035 criterion 6); a commit landing between the reading and the trace changes nothing (REQ-0036 criteria 5 and 12); the after-commit step names one commit when the head moves (REQ-0036 criterion 1); `created` is held by src/gzkit/schemas/ledger.json; and the every-verb test gains `gz wp attach` and `gz mx rts carry` and asserts the fingerprint values.
2. Close the last window in the after-commit step: the hook starts Python before it reads the head, so another session's commit in that moment could take the wrong session. Have the hook's shell pass `git rev-parse HEAD` as it starts, in render_recorder_hook in src/gzkit/hooks/commit_ledger.py, and reinstall it with `uv run -m gzkit.hooks.commit_ledger --install`.
3. Look through the same path for any other act on a stale reading before spending the last review.
4. Prove the three requirements from recorded runs: NoticedTests and SavedTests for REQ-0035, PlacedTests and TracedTests for REQ-0036, ReportTests and AcceptTests for REQ-0034.
5. Run round three through gz arb step with Codex on an archive copy, its brief limited to round two's repairs. Then gz wp order accept, the final inspection, and the plain Gate 5 page. Never write the operator's words.
6. On Gate 5, close RO-0007 as proceed and clear the step 2b line in the contract and on AGENTS.override.md.
7. Then finish line 3025, the old labels in the package pages, and step 3, the four commands.

## Pending Work / Open Loops

- Five findings are open on RO-0007 until round three verifies them: ro-0007-staged-store-erases-intervening-content, ro-0007-check-creates-ledger-lock-file, ro-0007-editor-save-lost-before-replacement, ro-0007-trace-mixes-snapshot-with-later-head and ro-0007-recorder-books-a-moved-head. Two more carry no requirement id: the schema field and the missing verbs in the test.
- DSC-0017 and DSC-0020, answered by RO-0005, are still open: clearing them needs a maintenance entry, which only a stamped performer on a running order can book. RO-0007 is such an order.
- DSC-0015, DSC-0016, DSC-0018 and DSC-0019 wait for acceptance preparation, as the operator accepted at step 2's Gate 5.
- Departures DFS-2 and DFS-3 stand on REQ-0032 and REQ-0033, which REQ-0035 and REQ-0036 supersede.
- Contract decisions 4 to 8 are open, asked one at a time, and lines 3077 and 3079 need a ruling.

## Verification Checklist

- `uv run gz wp order show RO-0007-fingerprints-one-way` reads commenced.
- `uv run gz wp acceptance RO-0007-fingerprints-one-way status` names the five open findings.
- `uv run -m unittest -q tests.commands.test_catalog_fingerprint` passes 44 tests.
- `uv run python .gzkit/chores/catalog-fingerprints/check_fingerprints.py` reports 0 changes made outside gz.

## Evidence / Artifacts

- `src/gzkit/models/catalog_store.py`
- `src/gzkit/governance/trust_audits/catalog.py`
- `src/gzkit/hooks/commit_ledger.py`
- `tests/commands/test_catalog_fingerprint.py`
- `.gzkit/chores/catalog-fingerprints/CHORE.md`
- `AGENTS.override.md`
- `docs/governance/harbor-pilotage-candidate-2026-10-15.md`

## Shift Turnover

Composed from the ledger as it stood at 2026-12-30T07:31:40+00:00 ; an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- `RO-0007-fingerprints-one-way` (RP-0005-work-packages) commenced

## Settled Rulings

3376 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
