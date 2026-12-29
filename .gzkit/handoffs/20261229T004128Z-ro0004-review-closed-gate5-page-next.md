---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-29T00:41:28Z'
agent: claude-code
continues_from: .gzkit/handoffs/20261228T102139Z-ro0004-three-landed-drydock-agents-md-likely.md
---

## The Picture

### Tactical

All five catalog requirements of RO-0004 are built and on main: edit, freeze lock, safer resumes, reopen and withdraw. Its three reviews are used, and the operator accepted the one problem left. The last check, the red-green pair on commit 18bb7fa5c, was stopped so the operator could clear the session. It had been open from 17:26 to 00:41 UTC, over seven hours by the clock, some of which the machine may have slept, and had not finished; it wrote no receipt. After that come one inspector's signature, the plain page the operator reads, the order's acceptance and final inspection, and Gate 5.

### Operational

Path 1 of five is done; RO-0004 is part of path 3, taken early. After it closes: a small follow-up order in RP-0005 with two requirements the operator has approved, then path 2, the rest of path 3, the repair path, the release path, the exit work and the sea trial. In the way: a design problem in how saves are recorded, to be put to the operator before that follow-up order is planned, and eight long-standing test failures the exit work owns.

### Strategic

The aim is unchanged: replace the ADR-to-OBPI process with one that works end to end. The operator likes that requirements are now managed by commands, and is working elsewhere on managing canon the same way, with light tooling, for every GovZero project. That adds no work here. The one-page drydock instructions replaced 27 rule files for now; the operator feels the difference, and the files return at the exit unless ruled otherwise.

## Current State Summary

**RO-0004-catalog-verbs-after-entry, in RP-0005-work-packages, is commenced and close to Gate 5.** REQ-0023 to REQ-0027 are built. REQ-0023 left the order by a departure (DFS-1), so the order's sign-off covers REQ-0024 (edit), REQ-0025 (lock), REQ-0026 (reopen) and REQ-0027 (withdraw).

- **Review:** three rounds by an outside reviewer (Codex). Round three approved REQ-0024, REQ-0025 and REQ-0027 and left one finding on REQ-0026, which the operator accepted as a known limit. The acceptance is recorded with `human-review`, and no finding is open.
- **Proofs:** four, current, run after the last code change. Any change under src, tests, features, data or scripts makes them stale.
- **Last full suite,** on the tree committed as `92f8ff207`: 15,988 tests, 8 failures, all known from before this order.
- **The last check:** The last check, the red-green pair on commit 18bb7fa5c, was stopped so the operator could clear the session. It had been open from 17:26 to 00:41 UTC, over seven hours by the clock, some of which the machine may have slept, and had not finished; it wrote no receipt.

**The drydock page,** `AGENTS.override.md`, gained three things today on the operator's words: *Stay aligned* first, *Keep to the design* second, and *How review ends*.

## Important Context

- **Read `AGENTS.override.md` first.** Before Gate 5 it asks for one plain page of five answers, compared with the statement made before the work, and a line saying whether the design changed.
- **The statement to compare with** is in `docs/governance/ro-0004-replacement-requirements-draft-2026-12-23.md`, *What this work is for, confirmed 2026-12-28*. It was written late, after the build, and the page must say so.
- **Explain in plain words.** The operator was confused by a question put in shorthand about reviews and Gate 5. Lettered choices are fine after a full explanation. After five rulings in one sitting, stop and sum up.
- **The reopen exit broke in all three reviews, so stop patching it.** The cause: gzkit books that a save is starting, then writes the store, and never records that the write finished, so it guesses when a failed save was finished later (DSC-0017, DSC-0020). The likely cure is to record it, which changes the design. Put it to the operator before the follow-up order is planned.
- **The follow-up order's two requirements are approved and not written.** Each repeats its original word for word, with one addition. Superseding REQ-0024, criterion 15: the check names an unverified start on every run, *"a run that fails on a malformed catalog file included"*. Superseding REQ-0023, criteria 1 and 4: *"whatever value was written by hand, one the file's schema passes and the model refuses included"*. One change to `audit_catalog` in `src/gzkit/governance/trust_audits/catalog.py` meets both, tried in a throwaway copy: call `_advise_unverified` before the schema check, and turn the model's validation error from `load_catalog` into a finding beside `_entry_findings`. A stray newline at the end of an id shows the second case.
- **RO-0005 was approved, then set aside.** The operator first approved stopping RO-0004 for a new order; the new review rules made that unneeded, and they ruled to keep RO-0004 going.
- **A safe command for the page,** tried in a copy: `uv run gz catalog edit REQ-0024 --field statement --value "Something easier." --editor g0 --approver g0`. It is refused because the requirement is locked, exits 3 and writes nothing.
- **Do not commit while `gz arb pair` runs:** it writes the ledger, and the commit hook sets unstaged changes aside.

## Decisions Made

- [operator-ruled] RP-0005's footprint takes reopen's and withdraw's four new files (verbatim: "yes, approve the change order for those four files").
- [operator-ruled] A package written but never initiated does not block a withdrawal (verbatim: "A").
- [operator-ruled] The two requirements replacing REQ-0024 and REQ-0023 are approved as worded (verbatim: "I do").
- [operator-ruled] RO-0004 is not stopped for a new order (verbatim: "yes, keep RO-0004 going to round three").
- [operator-ruled] How review ends in drydock: a later review checks the fixes, a finding blocks only in normal use or if it can damage the ledger or Gate 5, and three rounds is the limit; as written in AGENTS.override.md.
- [operator-ruled] What RO-0004 is for, as summed up (verbatim: "confirm, I like how requirements are tool-managed.").
- [operator-ruled] Lettered choices are fine once explained (verbatim: "I don't mind multiple choice as long as it has ample explanation.").
- [operator-ruled] The reopen exit's case after a reinstated start is a known limit of REQ-0026 (verbatim: "I choose A").
- [operator-ruled] The closing check may count a ruling already made (verbatim: "But if you want to recapture something I've already ruled on, then please do.").
- [operator-ruled] Keep to the design stands second on the drydock page (verbatim: "model drifting from intent, huge. I put this as number 2.").
- [operator-ruled] The maintenance lease is renewed (verbatim: "renew the mx lease").
- [agent-chose] The closing check knows the operator's ruling by the receipt id the runtime mints, never by a name a reviewer types, and only after an independent review covered every requirement.

## Immediate Next Steps

1. Before rerunning the last check, tell the operator plainly that it did not finish in over seven hours by the clock, that the true length is unknown, and that a large commit may well leave some change unnoticed. The order's freeze declared the catalog validator, so Gate 5 waits on this pair and an inspector's signature. Recommend a way forward, and let the operator rule. The command is `uv run gz arb pair --commit 18bb7fa5c --point RO-0004-catalog-verbs-after-entry/red/validator:catalog`; time a few of its roughly 200 changes first for a real estimate. If it pairs, `gz wp inspect` takes its receipt.
2. Write the plain page `AGENTS.override.md` asks for: what gzkit can do now, one real command, what could break, what was accepted or saved for later, and what to look at first. Compare it with the confirmed statement and say whether the design changed. Beside it, give the list of non-blocking findings with a recommendation for each. Put both to the operator.
3. Run `uv run gz wp order accept RO-0004-catalog-verbs-after-entry`, then the final inspection, point `RO-0004-catalog-verbs-after-entry/final`, which Gate 5 waits on.
4. Ask for Gate 5 in the operator's own words. Never write them.
5. Then put the save-recording design problem to the operator, before planning the follow-up order.

## Pending Work / Open Loops

- DSC-0001 to DSC-0020 on RO-0004. DSC-0014, which removes the drydock page before the exit, is the one that blocks return to service. The page asks for a recommendation on each finding that does not block.
- Eight known test failures: the attestor verb list (`gz adr approve` and `gz adr retire`), stale guard canaries, a help text over 80 characters, a hooks guard, a document citing a missing module, the check-scope count, and two one-home-terms tests. They belong to the exit work.
- Round three's one non-blocking finding: a malformed catalog file hides the list of 11 unverified requirements. The recommendation is to save it for the follow-up order.
- Eleven repair requirements hold unverified starts, and take no edit until the operator accepts them.
- "Change order" is due to be renamed *revision* (W27), and the ruled project glossary is not built.
- The maintenance lease runs to 2026-12-29 11:54 UTC and is renewed on the operator's word.

## Verification Checklist

- `uv run gz wp acceptance RO-0004-catalog-verbs-after-entry status` shows no open finding; its blockers say what is still owed.
- `uv run gz wp runs` reads the order as not blocked.
- `git rev-list --left-right --count origin/main...HEAD` reads 0 and 0.
- `uv run gz wp discrepancy show` lists DSC-0001 to DSC-0020.
- Before pushing code, run the full suite; split over ten processes it takes about two minutes, and eight failures are known.

## Evidence / Artifacts

- `AGENTS.override.md`: the drydock page.
- `docs/governance/ro-0004-replacement-requirements-draft-2026-12-23.md`: the requirements, the rulings on them and the confirmed statement.
- `src/gzkit/commands/catalog_lifecycle.py` and `src/gzkit/catalog_ledger.py`: reopen and withdraw.
- `src/gzkit/work_package_run.py`: the reopen exit.
- `src/gzkit/mx/closing_review.py`: the closing check.
- `docs/user/manpages/catalog-reopen.md` and `docs/user/manpages/catalog-withdraw.md`: the two new manual pages.

## Shift Turnover

Composed from the ledger as it stood at 2026-12-29T00:41:28+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- `RO-0004-catalog-verbs-after-entry` (RP-0005-work-packages) commenced

## Settled Rulings

3354 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
