---
mode: CREATE
adr_id: null
branch: main
timestamp: '2027-01-01T21:38:32Z'
agent: claude-code
session_id: 7de582cc-8f36-47ac-8471-8f99c9c961ae
continues_from: .gzkit/handoffs/20270101T210233Z-design-lives-in-the-specification.md
---

## The Picture

### Tactical

Read HANDOFF.md at the top of the repository. Next: the operator's answer on where each part of gzkit belongs among the four integrity levels.

### Operational

Groups 1 to 5 and the four integrity levels are ruled. Group 6 waits for the rest of the levels.

### Strategic

The specification of gzkit's records goes into force once the levels and group 6 are ruled. Building follows.

## Current State Summary

This document books rulings into the searchable store and points to HANDOFF.md, which holds the account.

## Important Context

AGENTS.override.md, Handing off, has the rules.

## Decisions Made

- [operator-ruled] IEEE 1012 is the base for how hard work is checked, for its rigor, and its own names are used (verbatim: "We just recalibrate our levels to theirs.").
- [operator-ruled] Negligible, marginal, critical and catastrophic are the four integrity levels, one list and not two (verbatim: "There's 4 things there, so let's make them 4 things.").
- [operator-ruled] A false record is critical, and something decided in the operator's name is catastrophic (verbatim: "yes, false record is critical, deciding in my name is catastrophic").

## Immediate Next Steps

1. Follow HANDOFF.md.

## Pending Work / Open Loops

- Everything open is in HANDOFF.md and docs/governance/specifications/waiting-list.md.

## Verification Checklist

- HANDOFF.md ends with what became of the last handoff.

## Evidence / Artifacts

- HANDOFF.md

## Shift Turnover

Composed from the ledger as it stood at 2027-01-01T21:38:32+00:00 ; an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- `RO-0008-fingerprints-nothing-lost` (RP-0005-work-packages) accepted

## Settled Rulings

3405 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
