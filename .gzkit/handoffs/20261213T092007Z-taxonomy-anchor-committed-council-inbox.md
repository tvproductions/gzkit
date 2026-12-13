---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-13T09:20:07Z'
agent: claude-code
session_id: 662cd43d-7848-4c1f-af6c-11dc7d67d889
continues_from: .gzkit/handoffs/20261212T124137Z-work-structure-draft-council-sidecar-round-0002.md
---

## The Picture

### Tactical

Now: the anchor is committed in gzkit (eb4d88746) and copied into the council's inbox (4c3f489). It is one dated record that states the whole requirements, work and release taxonomy as it stands, with the prior ADR/OBPI structure, forty open or conflicting points and the 661-file corpus. Earlier this session, a reader hole was fixed and a lean uv-only Python hook landed. Next: the council round on the anchor, which waits on round 0002 being closed or carried forward on the council side.

### Operational

Did not move since 20261212T124137Z: 109 of 115 open contract lines block, the exit is not re-cut to the one goal, and RO-0002 is held. The anchor's § 6 now gives the operator one list of what canon leaves open or splits on. When the council's outcome returns, that list is the work that lands in RM § 13 and in the owning packages.

### Strategic

Unchanged since 20261212T124137Z. The new work structure is why the drydock exists, and it is now stated whole in one place for finalization. The council works through the owner, and gzkit records no decision origin. The 1.0 campaign is parked at 7 of 30.

## Current State Summary

This session did three things after the 12:41Z handoff.

1. Fixed a shared shell-reader hole and added a uv gate.
   - A comment line in a shell command hid every command after it from the destructive-command and verifier-pipe gates. The fix is `69c01fdcf`, fix(shell-reading).
   - The operator then had a hook built that refuses any Python interpreter run outside uv, on Bash and PowerShell, for Claude and Codex. It is `f37043917`, feat(hooks), lean on the operator's ruling: no enforcement claim and no canary.
2. Made the anchor. On the operator's direction to send the whole requirements model, and everything behind it, to the design council for finalization, the session ran seventeen full readers over the corpus at `f37043917`, with a closure check over their manifests. From canon it wrote one dated review record: `docs/governance/ieee/requirements-work-release-taxonomy-2026-12-13.md`, committed as `eb4d88746`. It holds:
   - every record's definition, purpose and relationships, each statement citing canon;
   - the prior ADR/OBPI structure and its succession;
   - the words;
   - forty places where canon is unclear or conflicts;
   - what is built;
   - the corpus of 661 files read.

   All 98 quotations were matched by script. `gz lint`, `mkdocs build --strict`, and `gz validate --cli-alignment`, `--one-home-terms` and `--documents` were clean on the file. It was pushed with the pre-push `gz check` passing.
3. Put it in the council inbox. A verbatim copy, and a note of the owner's words, went into the council's inbox as tvproductions/gzkit-council commit 4c3f489, pushed.

The session's records, and the 12:41Z handoff, are committed with this handoff.

## Important Context

- The anchor is a dated review record, not canon. RM § 13 stays the one home (W14). The one-home witness exempts the anchor through the ISO date in its path. When the council's outcome returns, the settled wording lands in RM § 13 in the operator's words, without citing the council (operator ruling of 2026-12-12: gzkit tracks no council provenance).
- The council reads only committed gzkit work, through gh at a named commit. The anchor's commit is eb4d88746.
- Round 0002, "way forward", is still open in the council repository. Another session holds uncommitted iteration-2 answers, comparisons and a draft decision.md there. The charter opens no new round until 0002's decision is seen through or dropped, so the clerk must close 0002 or carry this in as its next iteration. That is the owner's and the clerk's to do; this session committed only its two inbox files there.
- The operator's ruling of 2026-12-12 to keep the work package, with every work order opening inside one, is recorded only in the council's round, not in gzkit. The anchor's § 6 states that question from canon alone. If the operator wants it in canon, it must be issued in gzkit as their own directive.
- Review draft 1, docs/governance/work-structure-draft.md, is still untracked on purpose. The anchor replaces it. It must never be swept in by git add -A. The validators read it from the working tree, so --one-home-terms and --cli-alignment print findings against it, and none against the anchor.
- The readers' manifests (the line-range maps into the contract, the kit, the taxonomy and the code) exist only in this session's scratchpad. They are not committed.

## Decisions Made

- [operator-ruled] Build a hook that refuses Python run outside uv (verbatim: "yes, build the hook").
- [operator-ruled] Land the shared shell-reader fix first, then the hook (verbatim: "yes, land the reader fix first, then the hook").
- [operator-ruled] The uv hook stays lean, with no enforcement claim and no guard canary (verbatim: "Remove the canaries, keep the hook lean").
- [operator-ruled] Send the whole requirements model, and everything behind it, to the design council for finalization (verbatim: "I need to send the WHOLE THING - don't skip any part - over to the council to get it finalized/ratified", and "ALL prior elements we used ADRs/OBPIs, the new design, any notes about rationale").
- [operator-ruled] The agent's restatement of that scope was confirmed (verbatim: "you've got it").
- [operator-ruled] Commit the anchor as a dated review record at docs/governance/ieee/requirements-work-release-taxonomy-2026-12-13.md (verbatim: "why not?").
- [operator-ruled] The anchor is a good start, to be hashed out with the council through its inbox, followed by a handoff and git sync (verbatim: "that is a good start, let's hash it out with the council"; "the council has an inbox, so we need to use that"; "we need a handoff and git sync").
- [agent-chose] Took the council clerk's pasted proposal as the operator's direction, since the operator forwarded it: one anchor document, committed in gzkit, put to the council to finalize rather than tune. The council-side asks (the question's wording, the whole-reading answer form, the thin brief) were left to the clerk.
- [agent-chose] Kept the operator's 2026-12-12 keep-the-work-package ruling out of the anchor, because it is booked only in the council's round; the anchor's § 6 states the question from canon.
- [agent-chose] Read the corpus in full with seventeen readers, closed the gaps with a closure check over their manifests, and checked every quotation by script before committing.

## Immediate Next Steps

1. Ask the operator whether the council round on the anchor should open now. If so, the clerk shapes it from the inbox item in the council repository, after round 0002 is closed or carried forward.
2. Offer an independent fact-check of the anchor's paraphrases, by a fresh agent on another model. The quotations are already script-checked; the paraphrases are not.
3. When the operator brings the council's outcome back, fold it into RM § 13 in the operator's words, repair the canon-against-canon items of the anchor's § 6 under their owning packages, and commit under one task trailer.
4. Ask the operator whether review draft 1 (docs/governance/work-structure-draft.md, untracked) can now be deleted, since the anchor replaces it.
5. Only then return to the parked steps: the exit re-cut (A, B or C; B recommended), RO-0002's disposition, and the heart-row order.

## Pending Work / Open Loops

- The umbrella term. The agent proposed "work structure" for the whole, with "work level" for the epic/story/order/action ladder. The operator answered "yes, the whole thing, the requirements model", which settled scope, not the term. The term is unruled.
- Whether to commit the readers' manifests beside the anchor as navigation notes.
- The five gates in the new structure (anchor § 6 item 1). The operator's standing constraint "do not abandon the five gates without a discussion with me" applies.
- The running list from the hook work, none of it fixed:
  - the verifier-pipe gate does not treat uv run -m unittest as a verifier;
  - tests.test_hooks_guards TestMain test_main_returns_zero_on_clean_cwd fails on main;
  - the prefer-lsp hook refuses a grep that only reads a pipe (insight recorded; it fired again this session);
  - three stale canary bindings on catalog guards, and two claims with no canary (one-home-terms and one-home-terms-baselined);
  - leftover worktrees, including two agent worktrees on their own branches;
  - dispatch_stamp keeps its own comment stripper beside the shared reader.
- The 1.0 campaign stays parked at 7 of 30.

## Verification Checklist

- git status -sb shows main level with origin/main after the sync.
- gh api 'repos/tvproductions/gzkit/contents/docs/governance/ieee/requirements-work-release-taxonomy-2026-12-13.md?ref=eb4d88746' --jq .size returns 151423.
- gh api repos/tvproductions/gzkit-council/commits/4c3f489 shows the inbox commit with its two files.
- uv run gz validate --one-home-terms and --cli-alignment name the untracked draft only, never the anchor.
- uv run gz handoff rulings --search "WHOLE THING" returns this session's ruling.

## Evidence / Artifacts

- `docs/governance/ieee/requirements-work-release-taxonomy-2026-12-13.md`: the anchor, commit eb4d88746.
- `src/gzkit/shell_reading.py` and `tests/test_shell_reading.py`: the reader fix, commit 69c01fdcf.
- `src/gzkit/hooks/uv_python_gate.py`, `tests/hooks/test_uv_python_gate.py` and `.claude/hooks/uv-python-gate.py`: the uv hook, commit f37043917.
- `docs/governance/ieee/requirements-model.md`: the canon the anchor restates.
- The council inbox commit 4c3f489 in tvproductions/gzkit-council.

## Shift Turnover

Composed from the ledger as it stood at 2026-12-13T09:20:07+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- `RO-0002-landed-work-close` (RP-0012-contractor-kit) commenced

## Settled Rulings

3138 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
