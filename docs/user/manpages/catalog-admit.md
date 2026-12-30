# gz catalog admit

Admit one outcome with its REQs into the requirements catalog, on the operator's word.

## Usage

```bash
gz catalog admit --capability <CAP> --slug <slug> --statement <text> --owner <owner> \
  --source <door>:<record> --module <path> [--module <path> ...] [--reqs <file.json>] [OPTIONS]
gz catalog admit --resume <OUT-id> [--json]
```

## Options

| Flag | Description |
|------|-------------|
| `--capability` | The capability's code, one `data/catalog/capabilities.json` holds and not retired. Required to admit |
| `--slug` | The outcome id's last part, lowercase words joined by hyphens, frozen at minting. Required to admit |
| `--statement` | What the outcome delivers. Required to admit |
| `--owner` | Who owns the outcome. Required to admit |
| `--source` | The door it enters by and the record behind it, as `<door>:<record>`: `feature_package`, `rnd_disposition`, `deferred_finding`, `operator` or `adr`. Required to admit |
| `--module` | A literal path the outcome owns, its footprint. Repeatable; at least one required to admit |
| `--user-facing` | A user observes the outcome (requirements model decision 10) |
| `--governed-by` | An ADR whose decision governs the outcome. Repeatable |
| `--depends-on` | An outcome `OUT-` id, gate or `external:<slug>` it relies on. Repeatable |
| `--feature` | Its feature file, when user-facing |
| `--reqs` | A JSON list of REQ drafts admitted with the outcome; omitted, the outcome enters with none |
| `--resume` | Finish the booked admission of this `OUT-` id; takes no admission flag |
| `--json` | Output the admitted outcome and its REQ ids, or the restored ids, as JSON |
| `--quiet`, `-q` | Suppress non-error output |
| `--verbose`, `-v` | Enable verbose output |
| `--debug` | Enable debug mode with full tracebacks |

## Description

Intake is one act: admitting an outcome, and the requirements it carries, into the
catalog (the ruling and § Scope, `docs/governance/RP-0011-intake.md`). Admission
is on the operator's word and is separate from work selection. An outcome may enter with
no REQ; its specification's approval then needs at least one (operator, 2026-12-20).

- **What is minted.** The outcome's record id `OUT-nnnn-<slug>` and its code, its
  capability's code and the next dotted number (`RQW1.1`), counting every outcome the store
  or the ledger names, a retired one included; each REQ's `REQ-nnnn-<slug>`, in the one
  sequence. Nothing minted is typed.
- **What is checked.** The catalog as it would stand with the admission is read through
  every check `gz validate --catalog` runs, so a source that names no record, a module that
  names no path or an ADR that does not resolve is refused before anything is booked. A
  store that already breaks the catalog's rules refuses every admission; an outcome or
  requirement whose content is at fault is corrected with [`gz catalog edit`](catalog-edit.md).
- **A user-facing outcome.** It may enter before its feature file, scenarios and `@covers`
  tests exist; `gz validate --catalog` lists them until its REQs are SATISFIED or it is
  `verified`, and refuses what is missing from then on (requirements model decision 10).
- **The REQ draft file.** A JSON list; each entry carries `slug`, `statement`, `criteria`
  (each `state_or_input`, `required_outcome`, `evidence`), `kind` (`BEHAVIOR`, `SUPPORT`
  or `STRUCTURAL-FENCE`) and `significant`, and optionally `derives_from`, `applies_to`,
  `decided_by` and `supersedes`. Each REQ is admitted at revision 1, a member of the
  outcome.
- **The ledger first.** Inside the ledger's one lock the verb books the intake, the move
  from no state to `queued`, carrying the outcome record and the REQ ids admitted with it,
  and one `catalog_req_admitted` per REQ carrying its record; then it writes
  `data/catalog/outcomes.json` and `data/catalog/reqs.json`, record by record, each file
  staged beside itself and swapped in. Records it does not name are kept as they stand.
- **The finish.** Once the files are in place the verb books `catalog_write_finished`, naming
  each record written, under the same lock (REQ-0028). A failed write books none.
- **The save's own rows.** Every `gz` save of one of the six catalog files `gz` writes books
  `catalog_file_saving` before the file is written, each field it changes with its fingerprint
  as found and as it will be, and `catalog_file_saved` once the file is in place (REQ-0035).
  The outside-change check reads the files against these rows. A save with no second row did
  not finish; its resume settles it.
- **An unfinished write.** If a store write fails after the booking, the admission stands
  on the ledger and the verb names `--resume`. Until it is finished, every writer of the
  two files refuses new work, so a re-run of the first call cannot mint a duplicate, and
  `gz validate --catalog` reports it.
- **`--resume`.** Restores exactly the records the ledger admitted, each in its last booked
  form when a catalog verb changed it since, never minting and never booking an act again; it keeps every
  record it does not restore, and takes the full id or its short form `OUT-nnnn`. When it
  cannot establish what was admitted, or finds the outcome or a REQ admitted into it held in
  another form than its last booked one, it stops, names the record and each field that
  differs, and writes nothing (`REQ-0023-catalog-resume-refuses-altered`); it never finalizes
  it otherwise, as a zero-REQ admission least of all (operator, 2026-12-20). An admission is
  finished once every id it authorized stands in the store in that form. A resume that writes a
  record, or finds it written and its finish never booked, books that finish and
  no act; a save it finishes or settles books its own rows.

  Each record is read as its file holds it: a value that only converts to the booked one,
  `"1"` for `1` or `0` for `false`, is another value, and a record with a missing key, an extra
  one or a value of the wrong type is still named with its fields. An id the store holds more than once is
  refused by name, and so is a resume over any catalog file that fails its schema.

  When several records are missing together, run the resumes `gz validate --catalog` names, in
  its order. A restored record may point at one the ledger holds booked and the store still
  lacks: that one's own resume brings it back. A restore that would itself break a rule is
  refused with the finding, and writes nothing: the record points at what the ledger does not
  hold, its capability is gone, another outcome holds its code or number, its specification
  file does not exist, a user-facing outcome would then owe a feature file, scenario or test it
  lacks, or another record's hand-edited reference to it would close a cycle or name the wrong
  kind of record. A finding that reads the same without the restore stops nothing.

The pool door's `Pulled` mark is not written: `gz validate --catalog` refuses the
`feature_package` door until RP-0004's feature package store exists.

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | The outcome was admitted, or the resume restored or found nothing to restore |
| 1 | A required flag is missing or a resume carries an admission flag, or a catalog store is missing; nothing was booked or written |
| 2 | Usage error |
| 3 | A rule refused the admission, the store already breaks its rules, another write is unfinished, the store write failed after the booking, or the resume finds a record in another form than its last booked one or held more than once, finds a catalog file that fails its schema, or cannot restore as admitted without breaking a rule |

## Examples

Observed in a scratch copy of this repository, its catalog holding the eleven families,
the capability `RQW1` written first, and the operator's insight of 2026-12-21 on the ledger.
The REQ draft file holds one REQ:

```console
$ uv run gz catalog admit --capability RQW1 --slug catalog-intake --statement "The operator admits an outcome and its REQs into the catalog." --owner g0 --source operator:2026-12-21T05:35:22.914178+00:00 --module src/gzkit/commands/catalog_intake.py --reqs reqs.json
Admitted OUT-0001-catalog-intake (RQW1.1), queued, with
REQ-0012-admit-books-before-it-writes.
$ uv run gz catalog admit --capability RQW1 --slug catalog-approval --statement "The operator approves a specification." --owner g0 --source operator:2026-12-21T05:35:22.914178+00:00 --module src/gzkit/commands/catalog_lifecycle.py --json
{
  "outcome": {
    "capability": "RQW1",
    "code": "RQW1.2",
    "depends_on": [],
    "feature": null,
    "governed_by": [],
    "id": "OUT-0002-catalog-approval",
    "modules": [
      "src/gzkit/commands/catalog_lifecycle.py"
    ],
    "owner": "g0",
    "retired": false,
    "source": {
      "door": "operator",
      "record": "2026-12-21T05:35:22.914178+00:00"
    },
    "specification": null,
    "statement": "The operator approves a specification.",
    "user_facing": false
  },
  "reqs": []
}
$ uv run gz catalog admit --capability RQW9 --slug stray --statement "s." --owner g0 --source operator:2026-12-21T05:35:22.914178+00:00 --module src/
--capability 'RQW9' is not in data/catalog/capabilities.json. An outcome is
admitted under a capability the catalog holds, written first with `uv run gz
catalog capability` on the operator's word. Nothing was booked
or written; correct the call and re-run `uv run gz catalog admit --capability
<CAP> --slug <slug> --statement "<text>" --owner <owner> --source
<door>:<record> --module <path> [--reqs <file.json>]`.
```

A REQ write that fails after the booking, here forced by a directory standing where the
REQ file is staged, then removed, and the admission finished:

```console
$ uv run gz catalog admit --capability RQW1 --slug catalog-resume --statement "An admission is finished from the ledger." --owner g0 --source operator:2026-12-21T05:35:22.914178+00:00 --module src/gzkit/commands/catalog_intake.py --reqs reqs.json
The admission is booked on the ledger, and the store write failed ([Errno 21] Is
a directory:
'<copy>/data/catalog/reqs.json.
tmp'). Finish it with `uv run gz catalog admit --resume
OUT-0003-catalog-resume`, which restores exactly what was admitted or stops.
$ uv run gz catalog admit --resume OUT-0003-catalog-resume
Restored REQ-0013-admit-books-before-it-writes as last booked; its finish
is booked.
$ uv run gz catalog admit --resume OUT-0001-catalog-intake
OUT-0001-catalog-intake's admission is finished; nothing to restore.
```

## See also

[`gz catalog capability`](catalog-capability.md), [`gz validate --catalog`](validate.md),
[`gz wp req new`](wp-req-new.md)
