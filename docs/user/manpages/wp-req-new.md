# gz wp req new

Write one repair requirement with the next id, held on its repair package.

## Usage

```bash
gz wp req new <WP-id> --slug <slug> --statement <text> --criterion <STATE|OUTCOME|EVIDENCE> --kind <kind> --problem-report <issue> [OPTIONS]
gz wp req new <WP-id> --resume <REQ-id> [--json]
```

## Options

| Flag | Description |
|------|-------------|
| `WP-id` | The repair package the REQ is held on. Required |
| `--slug` | The id's last part, lowercase words joined by hyphens and opening with a letter, frozen at minting. Required to write one |
| `--statement` | Effect and rationale. Required to write one |
| `--criterion` | One acceptance criterion, its state or input, required outcome and evidence joined by `\|`. Required to write one, repeatable |
| `--kind` | `BEHAVIOR`, `SUPPORT` or `STRUCTURAL-FENCE`, the proof channel that binds it. Required to write one |
| `--problem-report` | The GitHub issue the REQ answers, one the package carries. Required to write one |
| `--aligns-to` | A catalog REQ of design the repair aligns to |
| `--supersedes` | The REQ this one supersedes, which stays whole |
| `--resume` | Finish the booked write of this REQ id; takes no other flag |
| `--json` | Output the REQ as JSON |
| `--quiet`, `-q` | Suppress non-error output |
| `--verbose`, `-v` | Enable verbose output |
| `--debug` | Enable debug mode with full tracebacks |

## Description

A repair requirement states what must hold again after a repair (requirements
model § 12). It lives in `data/catalog/reqs.json` beside the catalog's
requirements, one `REQ-nnnn-<slug>` sequence for both, marked `"specialization":
"repair"`. The verb writes it through the store's writer,
checking the edit against the rules `gz validate --catalog` reads before the
file is touched, so a refusal writes nothing.

- The id is the next `REQ-nnnn-<slug>` past every REQ of either specialization and
  every REQ id any ledger row names, a voided row included, at revision 1, so an id
  removed from the file is never minted again (requirements model § 2; GHI #1351). The number is padded to four digits
  and the slug is the caller's `--slug`, frozen at minting (§ 13.2); a slug
  that opens with a digit or carries capitals is refused.
- It is held on a repair package that is initiated and not closed, since the
  package stays open while its REQs are found. A work
  package is refused.
- Its problem report is a GitHub issue the package carries (the ruling: the issue
  stays the problem report).
- `--aligns-to` names a catalog REQ the store holds. `--supersedes` names another
  repair REQ the store holds: superseding a catalog REQ is a remodel, which goes
  through the catalog's path.
- Any kind serves, so a docs repair is an honest `SUPPORT` REQ.

A store that breaks its rules before the call refuses every write, naming its
findings and pointing to `uv run gz validate --catalog`, since the fault is the
store's and not the call's.

Inside the ledger's one lock the verb books `repair_req_started`, carrying the REQ
as written, before `data/catalog/reqs.json` changes (REQ-0024). If the store write
then fails, `gz validate --catalog` names the REQ and every writer of the catalog's
outcome and REQ files refuses new work until `--resume` finishes it: it writes
exactly the booked record, never minting and never booking it again, or refuses when
the store holds the id in another form. Each write that ends, a resume's too, books
`catalog_write_finished` (REQ-0028).

The verb writes repair REQs only; catalog REQs are RP-0011's intake. A written REQ's
text is clarified only through `gz catalog edit`, which counts the edit in
`revision`; a change to its obligation is a new REQ carrying `--supersedes`.

## Examples

Observed in a scratch project holding repair package `RP-0001-stamp` (initiated,
carrying #1301), work package `WP-0002-resume`, and, for the `--supersedes`
refusal, catalog REQ `REQ-0003-resume`:

```console
$ uv run gz wp req new RP-0001-stamp --slug import --statement "The stamp generator imports by its public name." --criterion "the hook is generated|it imports a public name|the import ratchet test" --kind BEHAVIOR --problem-report 1301
Wrote REQ-0001-import, a repair REQ held on RP-0001-stamp.
$ uv run gz wp req new RP-0001-stamp --slug import-shared --statement "The generator and its test share one public name." --criterion "the hook is generated|it imports a public name|the import ratchet test" --kind BEHAVIOR --problem-report 1301 --supersedes REQ-0001-import
Wrote REQ-0002-import-shared, a repair REQ held on RP-0001-stamp.
$ uv run gz wp req new RP-0001-stamp --slug stamp --statement "S." --criterion "the hook is generated|it imports a public name|the import ratchet test" --kind SUPPORT --problem-report 7
Repair REQ REQ-0003-stamp names problem report #7, which RP-0001-stamp does not
carry. The rulings are in docs/governance/RP-0012-contractor-kit.md. Nothing
was written; correct the call and re-run `uv run gz wp req new <WP-id> --slug
<slug> --statement <text> --criterion '<state>|<outcome>|<evidence>' --kind
<kind> --problem-report <issue>`.
$ uv run gz wp req new WP-0002-resume --slug stamp --statement "S." --criterion "the hook is generated|it imports a public name|the import ratchet test" --kind BEHAVIOR --problem-report 1301
Repair REQ REQ-0003-stamp is held on WP-0002-resume, which is a work
package. The rulings are in docs/governance/RP-0012-contractor-kit.md.
Nothing was written; correct the call and re-run `uv run gz wp req new <WP-id>
--slug <slug> --statement <text> --criterion '<state>|<outcome>|<evidence>'
--kind <kind> --problem-report <issue>`.
$ uv run gz wp req new RP-0001-stamp --slug 1stamp --statement "S." --criterion "the hook is generated|it imports a public name|the import ratchet test" --kind BEHAVIOR --problem-report 1301
--slug '1stamp' is not lowercase words joined by hyphens, opening with a letter.
It is the last part of the REQ's id, REQ-nnnn-<slug> (requirements model §
13.2). Nothing was written; correct the call and re-run `uv run gz wp req new
<WP-id> --slug <slug> --statement <text> --criterion
'<state>|<outcome>|<evidence>' --kind <kind> --problem-report <issue>`.
$ uv run gz wp req new RP-0001-stamp --slug stamp --statement "S." --criterion "only|two" --kind BEHAVIOR --problem-report 1301
--criterion 'only|two' is not three non-empty parts joined by '|'. A criterion
names its state or input, required outcome, evidence (requirements model § The
records). Nothing was written; correct the call and re-run `uv run gz wp req new
<WP-id> --slug <slug> --statement <text> --criterion
'<state>|<outcome>|<evidence>' --kind <kind> --problem-report <issue>`.
$ uv run gz wp req new RP-0001-stamp --slug stamp --statement "S." --criterion "the hook is generated|it imports a public name|the import ratchet test" --kind BEHAVIOR --problem-report 1301 --supersedes REQ-0003-resume
Repair REQ REQ-0004-stamp supersedes catalog REQ REQ-0003-resume; a remodel of a
catalog REQ goes through the catalog's path, and a repair REQ supersedes only a
repair REQ. The rulings are in
docs/governance/RP-0012-contractor-kit.md. Nothing was written; correct the
call and re-run `uv run gz wp req new <WP-id> --slug <slug> --statement <text>
--criterion '<state>|<outcome>|<evidence>' --kind <kind> --problem-report
<issue>`.
$ uv run gz wp req new RP-0009-ghost --slug stamp --statement "S." --criterion "the hook is generated|it imports a public name|the import ratchet test" --kind BEHAVIOR --problem-report 1
Work package 'RP-0009-ghost' is not in data/catalog/work_packages.json. A repair
REQ is held on a package the catalog holds; create one with `gz wp new`.
```

The second REQ as written to `data/catalog/reqs.json`:

```json
{
  "id": "REQ-0002-import-shared",
  "statement": "The generator and its test share one public name.",
  "criteria": [
    {
      "state_or_input": "the hook is generated",
      "required_outcome": "it imports a public name",
      "evidence": "the import ratchet test"
    }
  ],
  "kind": "BEHAVIOR",
  "revision": 1,
  "supersedes": "REQ-0001-import",
  "specialization": "repair",
  "held_on": "RP-0001-stamp",
  "problem_report": 1301,
  "aligns_to": null
}
```

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | Written, or the resume restored or found nothing to restore |
| 1 | The work package is not in the store, a required flag is missing, or a resume carries another flag |
| 2 | Usage error |
| 3 | The REQ is refused: the slug, a criterion, a field, the package's kind or state, the problem report, `--aligns-to`, `--supersedes`, a store already breaking its rules or another write unfinished, nothing written; the store write failed after the booking; or the resume cannot restore as booked |

## See also

[`gz catalog edit`](catalog-edit.md), [`gz wp req record-start`](wp-req-record-start.md),
[`gz wp order new`](wp-order-new.md), [`gz wp new`](wp-new.md),
[`gz validate --catalog`](validate.md)
