# CHORE: catalog-fingerprints — Changes Made Outside gz

**Lane:** Lite
**Slug:** `catalog-fingerprints`

---

## Overview

The ledger holds what `gz` last wrote to each of the six catalog files it writes:
capabilities, outcomes, requirements, orders, work packages and return to service packages.
This chore names each record that reads otherwise and who changed it. Families, externals and
delivery events have no `gz` command and are left out (operator, 2026-12-29: "A").

## Policy and Guardrails

- **It reports and never blocks.** `gz wp order accept`, `gz wp order close` and
  `gz patch release` print the same findings and go on.
- **It writes nothing**, to the catalog or the ledger.

## Workflow

### 1. Look for changes — observe

```bash
uv run python .gzkit/chores/catalog-fingerprints/check_fingerprints.py
```

Each finding names the file, the record, the fields, and the commit, package and session that
made the change. A part no record holds reads `unknown`. The session is the committer's.

The check never guesses. Where a save left a copy beside a file, `<file>.<digest>.kept`, `<file>.gz.tmp` or, on Windows, `<file>.gz.out`, an
editor saved the file while `gz` did, or a save was stopped. Compare the copy with the file,
make any edit it holds again with its `gz` command, then delete the copy: the check names it
until then. Where a save did not finish it says so. Where its command
has a `--resume`, run that. Where it has none, look at the file: if the change is not there, run
the command again; if it is, the next `gz` save of the file settles it. Then run this step again. Another session may
be saving at that moment, so run this step once more before acting on it. Where the evidence
cannot say whether a commit came before or after `gz`'s last clean save of the field, it lists
each commit that may have made the change and says their order is unknown.

### 2. Restore what was changed — propose

1. Put each named field back as `gz` last wrote it. For an outcome or a requirement,
   `uv run gz validate --catalog` prints that content. For the other four files, find it so:
   - a commit is named: `git show <commit>^:<file>` prints the file before it;
   - no commit shows it: `git show HEAD:<file>` prints the file before it;
   - `gz` also saved that field after the content either prints: put that content back, then run
     that `gz` command again. Its result reads as `gz` last wrote it.
   - Git holds no earlier copy, because neither the record's first save nor the hand change was
     committed: take the hand change out and run the original `gz` command again, or use a saved
     copy.
2. If the change was wanted, make it again with its `gz` command. If a `gz` command wrote over
   the same field after the change, run that command again too.
3. Run step 1 again. It names nothing once each field is back.

## Acceptance Criteria

`acceptance.json` holds step 1. A failing criterion is a finding to restore.
