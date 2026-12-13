---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-13T11:52:38Z'
agent: claude-code
session_id: 20fbec54-c73a-46f8-be0a-3f934529ceda
continues_from:
- .gzkit/handoffs/20261213T095310Z-council-review-ask-round-0002-deferred.md
- .gzkit/handoffs/20261213T095402Z-session-exit-bookmark.md
---

## The Picture

### Tactical

Now: the question to the council is final. The operator revised it so it names the document under review and its gzkit commit, and requires every finding, agreeing or disagreeing, to cite the gzkit file and line at eb4d88746. It is in the council inbox, approved, at council commit b611597. Next: the council's own session opens the round; the result comes back to gzkit, most likely as a GitHub issue, and the agent folds it into the requirements model § 13.

### Operational

Did not move since 20261213T092007Z: 109 of 115 open contract lines block, the exit is not re-cut, and RO-0002 is held. The MX lease is past its term (booked at this session's start), so it must be renewed through gz-mx before any drydock work. The parked drydock steps wait behind the council's result.

### Strategic

Unchanged since 20261213T092007Z: the new work structure, stated whole in the taxonomy record, goes to the council for final review through the owner. One addition: until the taxonomy is settled, material that shapes it is collected, not pruned.

## Current State Summary

Resumed 20261213T095310Z (Fresh) and verified its claims: the inbox request was committed (3ea1eb0, c53aaf3, ef14bf1), its question was still a draft, no council result had arrived (newest open GHI #1451, 2026-12-11), and main matched origin. The operator then revised the council question over four turns and approved it; the agent edited the inbox request in the council checkout, committed only that file by path, and pushed it as b611597, leaving the other session's uncommitted round-0002 work untouched. Advised step 3 (a gzkit-side fact-check of the taxonomy record) was dropped: the council charter gives that duty to its own fresh-agent fact-checker. Advised step 4 (delete review draft 1) was declined by the operator: keep collecting taxonomy material until it is settled. Three handoff decisions and two insights (one improvement, one defect) were booked.

## Important Context

The council charter (tvproductions/gzkit-council README.md § Evidence and skills/gz-council/SKILL.md § Fact-check) has one fresh agent, on a different model from the author, check the round brief before the seats go out, each seat answer before the comparison, and the draft decision before commit. A gzkit-side check of the same material duplicates it; read that charter before proposing any check of council work. The council checkout at ~/Documents/Code/gzkit-council still holds another session's uncommitted round-0002 work (iteration-2 answers, comparisons, decision.md, README.md and gz-council skill edits); commit there only by path, never sweep. Review draft 1, docs/governance/work-structure-draft.md, stays untracked by the operator's ruling; a byte-identical copy is committed in the council repository as rounds/0002-way-forward/2026-12-12-work-structure-articulation.md. Against it, gz validate --one-home-terms prints five findings (it defines task, work order, work package, story and return to service package outside § 13) and --cli-alignment prints three (it names planned gz catalog commands); both are expected for a draft and block nothing. Never stage with git add -A while it sits in the tree. The handoff evidence check resolves only tracked files, so the untracked draft is named in prose, not as an evidence path.

## Decisions Made

- [operator-ruled] The council question must name its document and require proof for every finding, agreeing or disagreeing (verbatim: "what document? if they disagree, or agree, they had better back it up with facts; agents are lazy.").
- [operator-ruled] State the evidence duty without a penalty clause (verbatim: "why give the agent the impression that non-compliance is an option?").
- [operator-ruled] Cut the owner's-words alternative and the agreeing-is-a-claim sentence (verbatim: "not needed: \", or quote the owner's words\"" and "redundant: \"Agreeing is a claim and needs the same proof.\"").
- [operator-ruled] Put the revised question in the council inbox (verbatim: "yes, put it in the inbox").
- [operator-ruled] Keep review draft 1 and collect taxonomy material until the taxonomy is settled (verbatim: "I'm not sure I'm ready to get rid of anything that's shaping the taxonomy up. So I'd rather collect things about the taxonomy until we get it settled than lose some critical piece of information that did the best job of tying it together.").
- [agent-chose] Dropped advised step 3, the gzkit-side fact-check, on the council charter's fact-check duty, after the operator asked "we do it here? i thought the council, or the council's clerk, did that?".
- [agent-chose] Recorded the inbox request's opening line as the owner having revised and approved the question, quoting their approval.

## Immediate Next Steps

1. Wait for the council's result. The operator expects it as a GitHub issue on tvproductions/gzkit. When it arrives, work it as the operator's directive: fold the settled wording into the requirements model § 13, repair the disagreeing rules the taxonomy record's § 6 lists under their owning packages, and commit under one task trailer.
2. Before any drydock work, renew the MX lease through the gz-mx skill; the lease expired and the expiry was booked at this session's start.
3. Then the parked drydock steps, each put to the operator one at a time after reading the canon that owns it: the exit re-cut (A, B or C; B recommended), RO-0002's disposition, and the heart-row order.

## Pending Work / Open Loops

- On the council side, the session that runs the council must record round 0002 as deferred, open the new round from the inbox request, fact-check its brief, and start the three seats.
- Review draft 1 stays untracked and kept; any further taxonomy material is collected, not deleted, until the taxonomy is settled.
- The operator's 2026-12-12 keep-the-work-package ruling still lives only in the council's round 0002, not in gzkit.
- The resume defect insight of this session: an advised step was relayed without reading the canon that owns its subject; the next resume reads the owning canon for each step before presenting it.
- 40 chores overdue and 15 guard canaries awaiting operator review are announced at session start; neither is pulled here.

## Verification Checklist

- gh api 'repos/tvproductions/gzkit-council/commits?per_page=1' shows b611597 or a later commit.
- gh api repos/tvproductions/gzkit-council/contents/inbox/2026-12-13-taxonomy-review-ask.md --jq .content | base64 -d shows the heading The question with no draft marker, and the question naming eb4d88746 twice.
- gh issue list --repo tvproductions/gzkit --state open --limit 5 shows whether the council's result has arrived.
- git status --short shows docs/governance/work-structure-draft.md untracked and nothing else after the sync.
- uv run gz handoff rulings --search "collect things about the taxonomy" returns the keep-the-draft ruling.

## Evidence / Artifacts

- `docs/governance/ieee/requirements-work-release-taxonomy-2026-12-13.md`: the document under review, at eb4d88746.
- `.gzkit/insights/agent-insights.jsonl`: the council-inbox-ask improvement and the gz-session-handoff defect of 2026-12-13.
- `.gzkit/ledger.jsonl`: the lease-expiry event and three handoff_resume_decided events for this session.
- The council inbox request, inbox/2026-12-13-taxonomy-review-ask.md in tvproductions/gzkit-council, commit b611597.
- Review draft 1, the untracked work-structure draft under docs/governance, kept by ruling.

## Shift Turnover

Composed from the ledger as it stood at 2026-12-13T11:52:38+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- `RO-0002-landed-work-close` (RP-0012-contractor-kit) commenced

## Settled Rulings

3147 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
