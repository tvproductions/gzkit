<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# The drydock's own AGENTS.md (record, 2026-12-28)

In force since 2026-12-28, on the operator's word: *"yes, that's the rule, put the page in force"*. The page is `AGENTS.override.md` at the repository root. It replaces the normal agent instructions until the drydock closes.

The rule the operator confirmed: if a finding stops the task, fix it; otherwise list it and keep going.

## How the swap works

Nothing is renamed. Both tools can be told to read a different file, so the normal files stay where they are, unread.

| Change | Effect |
|---|---|
| Add `AGENTS.override.md` at the root, holding the page | Codex reads it instead of `AGENTS.md` |
| Add `.claude/CLAUDE.md`, one line importing the page | Claude Code reads the page |
| Add `claudeMdExcludes` to `.claude/settings.json`, naming root `CLAUDE.md`, root `AGENTS.md` and `.claude/rules/` | Claude Code skips the normal contract and all 27 rule files |
| `scripts/session_orientation.py` checks for the page | Session start names the page instead of `AGENTS.md` § Behavior Rules while the page exists |

**At the exit** (amended 2026-12-29; operator, verbatim: *"I am already SOLD, we'll reconstruct/readd these as needed."*)**.** The old instruction files do not all return. Before `gz mx exit` runs its full check, `AGENTS.override.md` is replaced by a page for normal service, since this one says gzkit is out of service. An old file, or a part of one, comes back only when it is needed. `gz mx exit` does none of this, so a blocking line on the list of discrepancies holds it: `DSC-0021-normal-service-instructions`, in place of `DSC-0014`.

**The plan before that,** kept for the record: delete `AGENTS.override.md` and `.claude/CLAUDE.md`, and remove `claudeMdExcludes` from `.claude/settings.json`, which brought every old file back.

## Why not rename to `.back`

Tested in a throwaway clone on 2026-12-28:

- The commit hook `surface-fidelity-cheap`, which stays on in the drydock, failed with 124 errors: 117 for contract sections it could not find and 7 for broken links.
- `gz agent sync control-surfaces` listed the renamed files among those it would write back, and any skill edit needs that sync.

## What was tested

In a second clone, with the first three changes in place:

- Codex loaded the page and not the normal contract.
- The same commit-hook check passed, as did the `surfaces`, `invariant-coherence`, `instructions-files-budget` and `distribution` validators.
- A full control-surface sync left all three changes intact.

**Not confirmed:** that a fresh Claude Code session loads only the page. Its documentation describes the setting, but test sessions started from inside this one loaded no project files at all, with or without the change. The first fresh session after the swap settles it.

## What still loads

The operator's own `~/.claude/CLAUDE.md`, the skill list, the hooks and the session-start text. Skills load in full only when used.
