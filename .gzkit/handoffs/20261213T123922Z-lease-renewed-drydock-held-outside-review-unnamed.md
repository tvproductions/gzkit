---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-13T12:39:22Z'
agent: claude-code
session_id: 57346836-b4d2-414f-b5b1-04898f13456f
continues_from: .gzkit/handoffs/20261213T115238Z-council-question-final-draft-kept.md
---

## The Picture

### Tactical

Now: nothing in flight. The lease was renewed, its records committed and pushed as c10b0f5b7, and two rulings landed: committed files no longer name the outside review service, handoffs included, and the drydock is held. Next: wait for the operator's directive on the taxonomy record.

### Operational

Held by the operator's ruling: 109 of 115 open contract lines block, the exit is not re-cut, RO-0002 stands open, and the lease runs to about 12:05Z on 2026-12-14. The parked drydock steps wait behind the operator's directive, part of which concerns the drydock itself.

### Strategic

Unchanged since 20261213T092007Z: the new work structure, stated whole in the taxonomy record, is under outside review through the owner, and taxonomy material is collected, not pruned, until it is settled. One addition: outside opinion reaches gzkit only as the operator's directive, never as a cited source.

## Current State Summary

The session resumed the handoff of 2026-12-13T11:52:38Z. On the operator's word the MX lease was renewed (gz mx renew, no guard run; the lock reads mx-session ACTIVE, ttl 1440m) and the resume ruling was booked as a proceed with the other advised steps set aside. The lease renewal, the ruling and the session-exit bookmark of 11:54:39Z were committed by path as c10b0f5b7 and pushed; the pre-push gz lint and gz check passed and main matched origin. The operator then ruled that gzkit's committed files no longer name or cite the outside review service the taxonomy question went to, handoffs included, and put the drydock on hold until the operator's directive returns. No repair work was done.

## Important Context

Committed files do not name or cite the outside review service: handoffs, insights, docs, rules, skills, commit messages and ledger operator-text alike. Questions go out in conversation with the operator and through that service's own tracker, never through a gzkit file, and what comes back is recorded here only as the operator's own directive. The operator has said the service may relax this; the strict ruling stands until the operator rules otherwise in this repository. Records committed before the ruling are dated records and stay as written, including line 600 of the taxonomy record, which is the record under review at eb4d88746. When quoting the operator verbatim, quote only words that do not name the service. Review draft 1, docs/governance/work-structure-draft.md, stays untracked by the operator's earlier ruling; never stage with git add -A while it sits in the tree, and name it in prose, not as an evidence path. The MX lease renewed at about 12:05Z on 2026-12-13 runs 24h; letting it lapse during the hold costs nothing, and renewal is the operator's call through the gz-mx skill.

## Decisions Made

- [operator-ruled] Renew the MX lease (verbatim: "renew the MX lease").
- [operator-ruled] Commit the lease renewal, the resume ruling and the bookmark now, then push (verbatim: "commit them now"; "Yes, push to origin").
- [operator-ruled] Committed files stop naming the outside review service from now on, handoffs included; dated records stay as written (verbatim: "yes, keep it strict, handoffs included").
- [operator-ruled] The drydock is on hold until the operator's directive returns, covering the exit re-cut, RO-0002's disposition and the heart-row order (verbatim: "we're kind of on a pause").
- [agent-chose] Quoted only the operator's words that do not name the service, so the record of the rule does not break it.
- [agent-chose] Booked the resume ruling with the advised wait and the parked drydock steps set aside, since the operator's word covered only the lease.

## Immediate Next Steps

1. Wait for the operator's directive on the taxonomy record (the record at eb4d88746). When it arrives, fold the settled wording into the requirements model § 13, repair the disagreeing rules the taxonomy record's § 6 lists under their owning packages, and commit under one task trailer.
2. When the operator lifts the drydock hold, renew the MX lease through the gz-mx skill if it has lapsed.
3. Then the parked drydock steps, each put to the operator one at a time after reading the canon that owns it: the exit re-cut (A, B or C; B recommended), RO-0002's disposition, and the heart-row order.

## Pending Work / Open Loops

The drydock is held by the operator's ruling: 109 of 115 open contract discrepancy lines block, the exit is not re-cut, and RO-0002-landed-work-close stands open. The operator may yet relax the no-naming rule; until a ruling lands here it is strict. 40 chores are overdue and 15 guard canaries await operator review; both announce and gate nothing, and neither was taken up while the drydock is held. Review draft 1 stays untracked and collects taxonomy material until the taxonomy is settled.

## Verification Checklist

uv run gz handoff resume prints the position and this handoff's picture. uv run gz obpi lock list shows the mx-session lease, ACTIVE until about 12:05Z on 2026-12-14 and LEASE EXPIRED after. git rev-list --left-right --count origin/main...HEAD prints 0 0 after the sync. git status --short shows only docs/governance/work-structure-draft.md untracked. git grep for the service's name in files this handoff and later commits add returns nothing.

## Evidence / Artifacts

- `.gzkit/handoffs/20261213T115439Z-session-exit-bookmark.md`, the bookmark folded here, committed in c10b0f5b7.
- `.gzkit/ledger.jsonl`, carrying the handoff_resume_decided proceed and the lease renewal for MX session 57346836.
- `docs/governance/ieee/requirements-work-release-taxonomy-2026-12-13.md`, the taxonomy record awaiting the operator's directive.
- `docs/governance/harbor-pilotage-candidate-2026-10-15.md`, the contract whose exit re-cut and repair orders wait behind the hold.

## Shift Turnover

Composed from the ledger as it stood at 2026-12-13T12:39:22+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- `RO-0002-landed-work-close` (RP-0012-contractor-kit) commenced

## Settled Rulings

3151 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
