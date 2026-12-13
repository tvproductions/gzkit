---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-13T09:53:10Z'
agent: claude-code
session_id: 662cd43d-7848-4c1f-af6c-11dc7d67d889
continues_from: .gzkit/handoffs/20261213T092007Z-taxonomy-anchor-committed-council-inbox.md
---

## The Picture

### Tactical

Now: the council has the taxonomy record and the owner's request to review it whole until it can be finalized, with no length limit. Round 0002 is deferred. Next: the operator approves the draft question, the council runs its round, and its result comes back to gzkit, most likely as a GitHub issue that the agent then folds into the requirements model.

### Operational

Did not move since 20261213T092007Z: 109 of 115 open contract lines block, the exit is not re-cut, and RO-0002 is held. The work-structure finalization is with the council, and the drydock's parked steps wait behind it.

### Strategic

Unchanged since 20261213T092007Z: the new work structure, now stated whole in one record, is going to final review. The council works through the owner, and gzkit records no decision origin.

## Current State Summary

Since the 09:20Z handoff, the review request went to the council. The agent drafted the owner's request to the design council and committed it to the council's inbox as tvproductions/gzkit-council `inbox/2026-12-13-taxonomy-review-ask.md`, through commits 3ea1eb0, c53aaf3 and ef14bf1, all pushed. The request:
- defers round 0002 in the owner's words;
- names the document under review: the taxonomy record at gzkit `eb4d88746`;
- carries a draft question for the owner to approve;
- departs from the charter for this one round: a whole reading instead of one recommendation, and no length limit;
- quotes the owner's goals;
- says the council's result comes back to gzkit as the owner's directive, most likely a GitHub issue.

In gzkit, the operator's correction that a question was "barely comprehensible english" was booked as an improvement insight and committed as `a07b196ca`. Both repositories were level with origin before this handoff.

## Important Context

- The council reads gzkit only at a named commit through gh; the document's commit is eb4d88746. gzkit records no council provenance: when the result arrives, it is worked as the operator's own directive, and nothing in gzkit names the council repository.
- The council checkout at ~/Documents/Code/gzkit-council holds another session's uncommitted round-0002 work: iteration-2 answers, comparisons, a draft decision.md, and edits to README.md and the gz-council skill. This session committed only its own inbox files there, by path. Never sweep that work.
- The draft question in the inbox request is the agent's wording, built from the council clerk's suggestion and the owner's words. The owner has not yet approved it.
- The operator's 2026-12-12 keep-the-work-package ruling still lives only in the council's round 0002, not in gzkit.
- Review draft 1, docs/governance/work-structure-draft.md, stays untracked; the taxonomy record replaces it. Never add it with git add -A.
- Questions to the operator are plain sentences that say who does what to which thing (the improvement insight of 2026-12-13 09:21Z).

## Decisions Made

- [operator-ruled] Start the council's review of the taxonomy record now; round 0002 is deferred (verbatim: "start the review now, round 0002 is deferred as it was to underdeveloped. I want them to look at this instead.").
- [operator-ruled] The agent drafts the council inbox request (verbatim: "You draft the inbox ask.").
- [operator-ruled] The council's result comes back to gzkit, likely as a GitHub issue (verbatim: "When the council is done, they'll send comething back to your inbox (prob a GHI I would think).").
- [operator-ruled] No length limit on the seats' reviews (verbatim: "don't limit it").
- [agent-chose] Committed the request to the council inbox as a draft for the owner's approval rather than opening a round. The charter leaves opening a round, and the question's final wording, to the session that runs the council and the owner.
- [agent-chose] Named the owner with they/them in the request, correcting a first draft.

## Immediate Next Steps

1. Ask the operator whether the draft question in the council inbox request is worded the way they want it put to the seats.
2. Wait for the council's result. The operator expects it as a GitHub issue on tvproductions/gzkit. When it arrives, work it as the operator's directive: fold the settled wording into the requirements model's § 13, repair the disagreeing rules the taxonomy record's § 6 lists under their owning packages, and commit under one task trailer.
3. Offer an independent fact-check of the taxonomy record's paraphrases by a fresh agent on another model. The quotations are already script-checked.
4. Ask the operator whether review draft 1 (docs/governance/work-structure-draft.md, untracked) can be deleted, since the taxonomy record replaces it.
5. Then the parked drydock steps: the exit re-cut (A, B or C; B recommended), RO-0002's disposition, and the heart-row order.

## Pending Work / Open Loops

- The draft question's wording awaits the operator's approval.
- On the council side, the session that runs the council must record round 0002 as deferred, open the new round from the inbox request, and start the three seats.
- The umbrella term ("work structure" for the whole, "work level" for the ladder) is unruled.
- Whether to commit the readers' manifests beside the taxonomy record is unruled.
- The running list from the hook work is unchanged and unfixed:
  - the verifier-pipe gate does not treat uv run -m unittest as a verifier;
  - test_main_returns_zero_on_clean_cwd fails on main;
  - the prefer-lsp hook refuses a grep that reads a pipe;
  - three stale canary bindings, and two claims with no canary;
  - leftover worktrees and agent branches;
  - dispatch_stamp's duplicate comment stripper.
- The 1.0 campaign stays parked at 7 of 30.

## Verification Checklist

- gh api repos/tvproductions/gzkit-council/contents/inbox/2026-12-13-taxonomy-review-ask.md --jq .size returns a size; the file's Length line reads "No limit".
- git status -sb in gzkit shows main level with origin/main, and only the untracked draft is left over.
- uv run gz handoff rulings --search "don't limit it" returns this session's ruling.

## Evidence / Artifacts

- `docs/governance/ieee/requirements-work-release-taxonomy-2026-12-13.md`: the document under review, commit eb4d88746.
- `.gzkit/insights/agent-insights.jsonl`: the plain-question improvement insight, commit a07b196ca.
- The council inbox request, inbox/2026-12-13-taxonomy-review-ask.md in tvproductions/gzkit-council, commits 3ea1eb0, c53aaf3 and ef14bf1.

## Shift Turnover

Composed from the ledger as it stood at 2026-12-13T09:53:10+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- `RO-0002-landed-work-close` (RP-0012-contractor-kit) commenced

## Settled Rulings

3142 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
