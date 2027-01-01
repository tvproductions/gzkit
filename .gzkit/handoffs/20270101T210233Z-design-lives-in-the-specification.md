---
mode: CREATE
adr_id: null
branch: main
timestamp: '2027-01-01T21:02:33Z'
agent: claude-code
session_id: 7de582cc-8f36-47ac-8471-8f99c9c961ae
continues_from:
- .gzkit/handoffs/20270101T153743Z-taxonomy-specification-published-in-draft.md
- .gzkit/handoffs/20270101T154404Z-session-exit-bookmark.md
- .gzkit/handoffs/20270101T164611Z-session-exit-bookmark.md
---

## The Picture

### Tactical

Read HANDOFF.md at the top of the repository. It replaces this kind of handoff from 2027-01-01. Next: walk the operator through the integrity levels.

### Operational

Groups 1 to 5 of the specification are ruled. Group 6 waits for the integrity levels. Nine decisions wait to be talked about, and RO-0008 waits for the operator's words.

### Strategic

Design lives in docs/governance/specifications, what is missing waits on its waiting list, and a handoff accounts for every item of the last one.

## Current State Summary

This document books the day's rulings into the searchable store and points to HANDOFF.md, which holds the account of where the work stands and what became of every item in the last handoff.

## Important Context

The operator switched gzkit to the handoff method of airlineops-next on 2027-01-01. AGENTS.override.md, Handing off, has the rules.

## Decisions Made

- [operator-ruled] A proof is current until its requirement changes, and need not be at the commit under review (verbatim: "A").
- [operator-ruled] Group 1, what must be true, is approved (verbatim: "looks good").
- [operator-ruled] When the world around gzkit changes, a broken promise is a repair and a new one is new work; any promise may be revised (verbatim: "A. And any old promise can be revised. And if we pivot and it feels more like new feature, that's okay too.").
- [operator-ruled] For work and releases, what sits above lists what sits below, and an order can stand alone (verbatim: "things up top list the things down below, and the atomic things can actually live independently if needed").
- [operator-ruled] The catalog keeps its links as they are (verbatim: "leave the catalog's links as they are").
- [operator-ruled] Group 2, work and change, is approved: an order may be revised while it is built except for its requirements, a repair may hand over to a work order, and a risk names every place it was found (verbatim: "yes, approve group 2 with the drops and the risk change").
- [operator-ruled] Group 3, showing it works, is approved with every field kept, and the four fields dropped in group 2 go back; fields are dropped from use, not from tidiness (verbatim: "yes, keep all 29 and put the group 2 fields back").
- [operator-ruled] Group 4, release and retirement, is approved; a retirement covers the smallest thing a user could rely on and names the promises it ends (verbatim: "yes, approve group 4 with that granularity and the added link").
- [operator-ruled] Group 5, learning and record keeping, is approved; a reviewer may approve a change of wording in a requirement, and only the operator a change of meaning (verbatim: "approve").
- [operator-ruled] gzkit is not an AI system, so IEEE 1012 and IEEE 730 may be used like the other standards (verbatim: "gzkit is NOT A GENERATIVE AI SYSTEM! This new nanny mode is too much.").
- [operator-ruled] The integrity level comes into the specification and sets how strictly each order is checked (verbatim: "A").
- [operator-ruled] The rulings against severity grades, risk scores and checks during the work are open again (verbatim: "we didn't have IEEE 1012 worked in, so my rulings were premature").
- [operator-ruled] gzkit switches to the handoff method of airlineops-next (verbatim: "yes, switch gzkit to the airlineops-next handoff way. but more importantly, let all three learn from each other.").
- [operator-ruled] gzkit.org becomes a site of its own, built with FHASTEX in gzkit-web (verbatim: "yes, create gzkit-web and build the first version").

## Immediate Next Steps

1. Follow HANDOFF.md.

## Pending Work / Open Loops

- Everything open is in HANDOFF.md and docs/governance/specifications/waiting-list.md.

## Verification Checklist

- HANDOFF.md exists at the top of the repository and ends with what became of the last handoff.

## Evidence / Artifacts

- HANDOFF.md
- docs/governance/specifications/waiting-list.md

## Shift Turnover

Composed from the ledger as it stood at 2027-01-01T21:02:33+00:00 ; an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- `RO-0008-fingerprints-nothing-lost` (RP-0005-work-packages) accepted

## Settled Rulings

3402 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
