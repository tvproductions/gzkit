# /gz-catalog

Write a capability to the requirements catalog through `gz catalog capability`, on the operator's word.

---

## Purpose

`/gz-catalog` exposes the canonical gz-catalog workflow for operator invocation. A capability groups outcomes in the requirements catalog (`data/catalog/capabilities.json`), and `gz catalog capability` is its only writer (RP-11 rulings 1, 6 and 7, `docs/governance/harbor-ro11-intake.md`).

## When to Use

Invoke this skill when the operator names a capability that a real outcome needs before it can be admitted. The entry verb refuses an outcome under a capability that has no record, so the capability is written first. The skill is operator-invoked only.

## What to Expect

The skill reads its canonical execution contract from `.gzkit/skills/gz-catalog/SKILL.md` (mirrored into `.claude/skills/` and `.agents/skills/`). The code is minted, the family's code and next number, never typed; the skill reports it once written.

## Invocation

```text
/gz-catalog
```

| Argument / Flag | Required | Description |
|-----------------|----------|-------------|
| *(see SKILL.md)* | — | Arguments are defined by the canonical skill contract |

## Supporting Files

| File | Role | Read/Write |
|------|------|------------|
| `.gzkit/skills/gz-catalog/SKILL.md` | Canonical skill contract | Read |
| `.claude/skills/gz-catalog/SKILL.md` | Claude mirror | Read |
| `.agents/skills/gz-catalog/SKILL.md` | Codex mirror | Read |

## Related Skills and Commands

| Related | Relationship |
|---------|-------------|
| [`gz catalog capability`](../manpages/catalog-capability.md) | The verb the skill wields |
| [skills index](index.md) | Browse the full skill catalog |
| [governance runbook](../../governance/governance_runbook.md) | Workflow context |
