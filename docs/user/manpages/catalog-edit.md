# gz catalog edit

Edit one field of an admitted outcome or requirement, on the record.

## Usage

```bash
gz catalog edit <OUT-id|REQ-id> --field <field> --value <content> --editor <who> --approver <who> [OPTIONS]
gz catalog edit <OUT-id|REQ-id> --field <field> --clear --editor <who> --approver <who> [OPTIONS]
gz catalog edit <OUT-id|REQ-id> --resume [--json]
```

## Options

| Flag | Description |
|------|-------------|
| `<OUT-id\|REQ-id>` | The record, by its id or its short form `OUT-nnnn` or `REQ-nnnn`. Required |
| `--field` | The field to edit, one of the closed list below. Required to edit |
| `--value` | The new content. Repeat it for each entry of a list field, and as `<state>\|<outcome>\|<evidence>` for each criterion; the entries given replace the ones held |
| `--clear` | Empty a list or an optional field, in place of `--value` |
| `--editor` | Who makes the edit. Required to edit |
| `--approver` | Who approved it. Required to edit |
| `--resume` | Write the booked edit whose store write failed; takes no other flag |
| `--json` | Output the booked event, or the fields written, as JSON |
| `--quiet`, `-q` | Suppress non-error output |
| `--verbose`, `-v` | Enable verbose output |
| `--debug` | Enable debug mode with full tracebacks |

## Description

A catalog record changes only through this verb, so every change to what was promised has a
history (`REQ-0024-catalog-edit-on-record`; RP-0005's rulings of 2026-10-31,
`docs/governance/RP-0005-work-packages.md`). Inside the ledger's one lock it books
`catalog_edited`, naming the record, the field, the content before and after, the editor and
the approver, and then writes the field. `gz validate --catalog` replays those events and
fails a record changed any other way.

The editable fields are these alone:

| Record | Fields |
|--------|--------|
| Outcome | `statement`, `modules`, `user_facing`, `owner`, `depends_on`, `governed_by`, `feature` |
| Catalog requirement | `statement`, `criteria`, `member_of`, `derives_from`, `applies_to`, `significant`, `decided_by` |
| Repair requirement | `statement`, `criteria`, `aligns_to` |

An edit to any other field is refused, naming the route that changes it or that none does.

- **A clarification.** An edit to a requirement's `statement` or `criteria` clarifies the text
  with the obligation unchanged. It raises the counter, the field stored as `revision`, by one,
  and resets neither proof, nor the approval in force, nor the rework count. A changed
  obligation is a new requirement that supersedes the old: `gz catalog req --supersedes`, or
  `gz wp req new --supersedes` for a repair requirement.
- **A renewal.** An edit to an approved outcome's `statement`, or one of `member_of` that takes
  a requirement out of or into an approved outcome, makes that outcome's approval due for
  renewal with `gz catalog approve`, which accepts it at an unchanged document and commit. The
  edit is refused when the outcome is in a state that takes no approval, or would be left with
  no requirement.
- **A move.** `member_of` never names an outcome that is `validated`, `released` or
  `withdrawn`, the states that take no new requirement.
- **The catalog's rules.** The catalog as it would stand is read through every check
  `gz validate --catalog` runs, and an edit that causes a finding is refused with it.
- **A cure.** A finding that already stands, and that the edit does not cause, refuses nothing.
  When a requirement derives from a need the PRD no longer holds, or an outcome is governed by
  an ADR that no longer resolves, this verb is what corrects it. Records broken by one change
  are corrected one edit at a time, in any order.
- **A store that differs from the ledger.** No edit is taken while any record is in another
  form than its last booked one or has no start, a booked write is unfinished, a booked record
  is missing, or an edit was booked around the lock. The refusal names each and its recovery.
- **A structure fault.** While a record breaks a structure rule, a module that names no path or
  a package's issue that is missing, `gz validate --catalog` reads no edge, so no edit can be
  judged and each is refused. The refusal also names the content the ledger holds for
  every record that differs from it: restore that, or correct the other file it names, then
  re-run.
- **A corrected act.** An edit, approval or start that `gz ledger correct` marks `discharged`
  still counts in a record's last booked form, since it was true when written. A `void` one
  never happened and does not count.
- **The lock** (`REQ-0025-catalog-lock-on-binding`). A requirement is bound by an order's
  freeze, by a work package's own freeze, or by a landed close that names it. No field of a
  bound requirement is edited, nor the `statement`, `modules` or `user_facing` of an outcome
  with a bound member, and the lock holds after that order or package closes. A repair
  requirement stays locked: supersede it. An outcome withdrawn by
  [`gz catalog withdraw`](catalog-withdraw.md) and every requirement in it are
  locked for good, and none moves into it. An outcome's `owner`, `depends_on`, `governed_by`
  and `feature` stay editable until a withdrawal. The lock is read before the field, the
  content and the catalog's rules, so an edit of a locked record is refused for the lock
  whatever else is wrong with it, except that an admission, start or approval left unfinished
  elsewhere is refused first, and finishing it then gives the lock's refusal. A bound
  requirement asked to move into a withdrawn outcome is refused for its binding.
- **A corrected binding.** A freeze, landed close or withdrawal that `gz ledger correct` marks
  `void` never happened, so it locks nothing. A `discharged` one did happen, and the lock holds.
- **A reopening.** Only [`gz catalog reopen`](catalog-reopen.md), on the operator's words,
  unlocks a bound catalog requirement it names and its outcome's fields, once no order or package still open holds
  them.
- **An unverified start.** A repair requirement whose start is marked unverified takes no edit
  until the operator accepts it with `gz wp req accept-start`.
- **A failed store write.** The edit stays booked and `gz validate --catalog` names the record,
  each field that differs, the content the ledger holds and `--resume`. Never edit again to
  finish it. Until it is finished, no freeze and no landed close takes that requirement, or a
  requirement of that outcome.
- **`--resume`** (`REQ-0023-catalog-resume-refuses-altered`). Finishes a booked edit and never
  books it again; it books the write's finish and the save's own rows ([`gz catalog admit`](catalog-admit.md)). It reads and writes inside the ledger's one lock, for the record's newest edit:
    - the store holds the form the edit was booked on, the counter included: it writes the
      booked form;
    - the store holds the booked form already: it reports the edit finished and writes nothing;
    - the store holds any other value: it refuses, naming the record and each field that
      differs, and overwrites nothing. Restore the content it names by hand. A value that only
      converts to the one expected, `"2"` for `2` or `0` for `false`, is another value, and so is
      a record with a missing key, an extra one or a value of the wrong type;
    - the store holds the id more than once: it refuses, naming the id. Keep one copy;
    - a catalog file fails its schema: it refuses with the finding;
    - the store lacks the record: it refuses, naming the resume that restores it, the edit
      included.

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | The edit was booked and written, or the resume wrote it or found it finished |
| 1 | The catalog holds no such record, `--field`, `--editor` or `--approver` is missing, not exactly one of `--value` and `--clear` is given, a resume carries another flag, or a catalog store is missing; nothing was booked |
| 2 | Usage error |
| 3 | A rule refused the edit, or the store differs from the ledger or breaks a structure rule, and nothing was booked; or the store write failed after the booking; or the resume found no booked edit, another value stored, the id held more than once or a catalog file that fails its schema, and wrote nothing |

## Examples

Observed in a scratch project holding two admitted outcomes:

```console
$ uv run gz catalog edit REQ-0001 --field statement --value "The first obligation, more clearly." --editor claude-code --approver g0
Edited REQ-0001-first's statement; its counter is now 2.
$ uv run gz catalog edit OUT-0001 --field depends_on --value OUT-0002-other --editor claude-code --approver g0
Edited OUT-0001-intake's depends_on.
$ uv run gz catalog edit OUT-0001 --field depends_on --clear --editor claude-code --approver g0
Edited OUT-0001-intake's depends_on.
$ uv run gz catalog edit OUT-0001 --field owner --value g0 --editor claude-code --approver g0
OUT-0001-intake's owner holds that content already. REQ-0024 rules the edit of a
catalog record. Nothing was booked or written; correct the call and re-run `uv
run gz catalog edit <OUT-id|REQ-id> --field <field> --value <content> --editor
<who> --approver <who>`.
```

A store write that fails after the booking, here forced by a directory standing where the REQ
file is staged, then removed, and the edit finished:

```console
$ uv run gz catalog edit REQ-0001 --field statement --value "The first obligation, more clearly." --editor claude-code --approver g0
The edit is booked on the ledger, and the store write failed ([Errno 21] Is a
directory:
'<copy>/data/catalog/reqs.json.gz.tmp'). Never edit again to finish it: `uv run gz
catalog edit REQ-0001-first --resume` writes the booked form or stops.
$ uv run gz catalog edit REQ-0001 --resume
Wrote REQ-0001-first's revision, statement as last booked; its finish is booked.
$ uv run gz catalog edit REQ-0001 --resume
REQ-0001-first's newest edit is finished; nothing to write.
```

Once order `WO-0001-build` has frozen `REQ-0001-first`, that requirement is locked, and so is
what its outcome promises, while the outcome's owner is not:

<!-- gz-validate-skip: command-shape -->
```console
$ uv run gz catalog edit REQ-0001 --field statement --value "Clearer." --editor claude-code --approver g0
REQ-0001-first's statement is locked: order WO-0001-build's freeze binds
REQ-0001-first (REQ-0025). Only a reopening on the operator's words unlocks it:
`gz catalog reopen OUT-0001-intake`, naming REQ-0001-first. REQ-0024 rules the
edit of a catalog record. Nothing was booked or written.
$ uv run gz catalog edit OUT-0001 --field owner --value crew --editor claude-code --approver g0
Edited OUT-0001-intake's owner.
```

## See also

[`gz catalog approve`](catalog-approve.md), [`gz catalog req`](catalog-req.md),
[`gz wp req accept-start`](wp-req-accept-start.md), [`gz validate --catalog`](validate.md)
