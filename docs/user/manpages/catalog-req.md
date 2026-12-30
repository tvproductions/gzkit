# gz catalog req

Admit one catalog REQ into an outcome already admitted, on the operator's word.

## Usage

```bash
gz catalog req --outcome <OUT-id> --slug <slug> --statement <text> \
  --criterion '<state>|<outcome>|<evidence>' --kind <kind> [OPTIONS]
gz catalog req --resume <REQ-id> [--json]
```

## Options

| Flag | Description |
|------|-------------|
| `--outcome` | The admitted outcome's `OUT-` id or its short form `OUT-nnnn`. Required to admit |
| `--slug` | The REQ id's last part, lowercase words joined by hyphens, frozen at minting. Required to admit |
| `--statement` | The obligation: its effect and rationale. Required to admit |
| `--criterion` | One acceptance criterion as `'<state>|<outcome>|<evidence>'`. Repeatable; at least one required to admit |
| `--kind` | `BEHAVIOR`, `SUPPORT` or `STRUCTURAL-FENCE`. Required to admit |
| `--significant` | Architecturally significant: a requirement that forces an architecture decision |
| `--decided-by` | The ADR deciding a significant REQ, once made |
| `--derives-from` | A PRD need it derives from. Repeatable |
| `--applies-to` | A target, for a Q-family NFR. Repeatable |
| `--supersedes` | The REQ this one supersedes, which stays whole |
| `--resume` | Finish the booked admission of this REQ id; takes no other flag |
| `--json` | Output the REQ record, or the restored id, as JSON |
| `--quiet`, `-q` | Suppress non-error output |
| `--verbose`, `-v` | Enable verbose output |
| `--debug` | Enable debug mode with full tracebacks |

## Description

Intake admits requirements into the catalog (RP-0011 § Scope,
`docs/governance/RP-0011-intake.md`). An outcome admitted with no REQ, or with fewer
than its specification comes to need, takes more here; its specification's approval needs
at least one (operator, 2026-12-20).

- The REQ is minted `REQ-nnnn-<slug>` in the one sequence, at revision 1, a member of the
  outcome. The outcome must be admitted, with its intake on the ledger, and in a state that
  takes a REQ: `queued` through `verified`, or blocked or deferred from one.
- The catalog as it would stand is read through every check `gz validate --catalog` runs. A
  store that already breaks the catalog's rules refuses the REQ; an outcome or requirement
  whose content is at fault is corrected with [`gz catalog edit`](catalog-edit.md).
- Inside the ledger's one lock the verb books `catalog_req_admitted`, carrying the REQ as
  admitted, then writes `data/catalog/reqs.json` record by record, keeping every other
  record as it stands.
- A REQ added to an approved outcome makes its approval stale: no state moves, and
  `gz validate --catalog` advises renewing it with `gz catalog approve` (requirements
  model § 13.6 correction 2).
- If the store write fails after the booking, the verb names `--resume`; until it is
  finished, every writer of the catalog's outcome and REQ files refuses new work.
  `--resume` writes the record exactly as admitted, never minting and never booking
  again; it books the write's finish and the save's own rows ([`gz catalog admit`](catalog-admit.md)). A REQ
  edited since and then missing from the store is written in its last booked form. A REQ the
  store holds in that form is finished, and nothing is written. One held in any other form is
  refused, naming the REQ and each field that differs, and nothing is overwritten
  (`REQ-0023-catalog-resume-refuses-altered`). `--resume` takes the full id or its short form
  `REQ-nnnn`.
- As [`gz catalog admit --resume`](catalog-admit.md) does, it reads a value that only converts
  to the booked one as another value, names a record whose keys or types are wrong with its
  fields, refuses an id the store holds more than once and any
  catalog file that fails its schema, and refuses a restore that would itself break a rule. An
  outcome the ledger holds booked and the store still lacks stops nothing: its own resume
  restores it.

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | The REQ was admitted, or the resume restored or found nothing to restore |
| 1 | A required flag is missing or a resume carries another flag, the outcome is not in the store, or a catalog store is missing; nothing was booked or written |
| 2 | Usage error |
| 3 | A rule refused the REQ, the outcome has no intake or takes no REQ, another write is unfinished, the store write failed after the booking, or the resume finds the REQ in another form than its last booked one or held more than once, finds a catalog file that fails its schema, or cannot restore the REQ without breaking a rule |

## Examples

Observed in a scratch copy of this repository, after the admissions shown in
[`gz catalog admit`](catalog-admit.md); `OUT-0002-catalog-approval` was admitted with no
REQ:

```console
$ uv run gz catalog req --outcome OUT-0002 --slug approval-needs-a-req --statement "An approval confirms at least one REQ covers the deliverable." --criterion "an outcome with no REQ|its approval is refused|the refusal" --kind BEHAVIOR
Admitted REQ-0014-approval-needs-a-req into OUT-0002-catalog-approval.
$ uv run gz catalog req --outcome OUT-0009 --slug stray --statement "s." --criterion "s|o|e" --kind BEHAVIOR
--outcome 'OUT-0009' is no outcome data/catalog/outcomes.json holds. A REQ is
admitted into an admitted outcome; admit it first with `uv run gz catalog
admit`.
$ uv run gz catalog req --resume REQ-0014-approval-needs-a-req
REQ-0014-approval-needs-a-req's admission is finished; nothing to restore.
```

## See also

[`gz catalog admit`](catalog-admit.md), [`gz catalog approve`](catalog-approve.md),
[`gz validate --catalog`](validate.md)
