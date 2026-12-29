# CHORE: mutation-checks — Canaries, Mutants and Red-Green Pairs

**Lane:** Lite
**Slug:** `mutation-checks`

---

## Overview

Every check that breaks or undoes code to see whether a test fails lives here. The
operator ruled on 2026-12-29: "Canaries, mutants, all that stuff off into chores." They run
on a schedule, when the operator has set aside time for that maintenance.

## Policy and Guardrails

- **It reports and never blocks.** No commit, push, order, Gate 5 or release waits on it.
- **It starts only when the operator asks.** No gate, hook, CI job or other chore calls it.
- **It repairs nothing by itself.** What it finds becomes a list, and the operator decides
  what to fix.
- **One round.** Do not rerun it after each fix; the next scheduled run sees the fixes.

## Workflow

### 1. Is each canary still current? — observe

```bash
uv run python .gzkit/chores/mutation-checks/check_mutations.py --bindings
```

A canary is reviewed against one safety check, claim and test. This names each one whose
subject has changed since.

### 2. Run the canaries — observe

```bash
uv run python .gzkit/chores/mutation-checks/check_mutations.py --canaries
```

Applies each canary's break to a copy of the tree, one after another, and names each break
that no test noticed.

### 3. Check the older failing-first records — observe

```bash
uv run gz validate --red-parity
```

### 4. Try one commit, only when the operator names it — observe

```bash
uv run gz arb red --commit <sha>
```

Undoes each change in the commit, one at a time, and runs its tests. A large commit can take
hours, so give the operator an estimate first.

### 5. Report — propose

Give the operator one list in plain words: what was not noticed, how much it matters and a
recommendation for each.

## Acceptance Criteria

`acceptance.json` holds steps 1 to 3. A failing criterion is a finding for the list.
