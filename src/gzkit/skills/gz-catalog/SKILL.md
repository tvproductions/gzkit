---
name: gz-catalog
persona: main-session
description: Use on the operator's word to write a capability to the requirements catalog through gz catalog capability.
category: governance-infrastructure
lifecycle_state: active
disable-model-invocation: true
owner: gzkit-governance
last_reviewed: 2026-12-20
metadata:
  skill-version: "0.1.1"
model: haiku
---

# gz-catalog

Write the requirements catalog's capability records with `gz catalog capability`
(RP-11 rulings 1, 6 and 7, `docs/governance/harbor-ro11-intake.md`).

## When

A capability is written on the operator's word, when its first real outcome needs it
(ruling 6): the entry verb refuses an outcome under a capability that has no record, so
a mistyped code at admission cannot create one (ruling 7). Write one only when the
operator names it; never write one to make an admission pass.

## Procedure

1. Take the family, the name and the one-sentence scope from the operator, verbatim.
   The family is one of the legend's codes in `data/catalog/families.json`.
2. Write the record. The code is minted, never typed: the family's code and its next
   number, a retired code never reused.

   ```bash
   uv run gz catalog capability --family <FAM> --name "<name>" --scope "<one sentence>"
   ```

3. Read the minted code from the confirmation and report it to the operator. Exit 1
   means the family is not in the legend or a catalog store is missing; exit 3 means a capability rule refused the
   record or the store already breaks one. Each writes nothing; the message names the
   recovery.

## Ends

The skill ends when the record is written, or refused with nothing written. It does not
admit an outcome, edit or retire a capability, or book a ledger event; none exists for a
capability record.
