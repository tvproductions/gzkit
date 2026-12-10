# gz mx enter

Open the Maintenance Hangar (MX mode).

## Usage

<!-- gz-validate-skip: command-shape -->
```bash
gz mx enter --rts RTS --reason REASON --attestor ATTESTOR [--scope ADR_OR_OBPI ...] [--level {hangar,drydock}] [--contract PATH]
```

## Arguments

| Argument | Description |
|----------|-------------|
| `--rts RTS` | The return to service package this opening serves, its id or short form (required; W32, GHI #1303). Write one with [`gz mx rts new`](mx-rts-new.md) |
| `--reason REASON` | Reason for entering MX mode (required; must be non-empty) |
| `--attestor ATTESTOR` | Operator identity (required; never an agent — only operators may open the hangar) |
| `--scope ADR_OR_OBPI ...` | ADRs/OBPIs under inspection (optional; 0 or more) |
| `--level {hangar,drydock}` | The standby level. `hangar` (default): most guards demote to advisory and the slow alarms stay on. `drydock`, safe mode (GHI #1244): guards demote, the slow alarms are off, and OBPI initiation and brief ceremony are suspended under the contract. `--mode {mx,safe}` is still accepted as an older spelling |
| `--contract PATH` | The safe-mode contract. Under `--level drydock` it is read from the `--rts` package, and a `--contract` given must name the same file; refused with `--level hangar`. Retires with `--level` (#1304) |

## Runtime Behavior

- Validates that `--reason` and `--attestor` are non-empty; fails closed (exit 1) if either is empty
  or whitespace-only — no marker is written, no ledger event is emitted.
- Resolves the return to service package (W32; contract § Rulings of 2026-12-10, act 4
  decisions 4 and 6; GHI #1303). `--rts` must name a record in
  `data/catalog/return_to_service.json` (exit 1 otherwise) that has not closed and backs no
  other opening (exit 3 otherwise). The level must agree with its specification: the
  drydock opens under an incident's package and reads its contract from the record, a
  disagreeing `--contract` refused; the hangar opens under a check level's (exit 3 on a
  mismatch).
- Checks the hangar is not already open (`marker.is_active`). Fails closed (exit 1) if it is.
- Acquires a session lock on the `lock_manager` token rail (`mx-session` key) to serialize
  concurrent entry attempts (ADR-0.0.74 Decision #4 — token-rail/lock_manager).
- Fires the airlock-IN membrane **before** writing the hangar marker (ADR-0.33.0 — the mx door
  crosses the SAME airlock the pipeline door does). The gate fires on **every** entry regardless
  of `--reason` (the reason selects ceremony weight, never whether the gate fires) and books one
  `airlock_in` L2 event. It is **diagnostic-only** at this tracer increment: a NO-GO is surfaced
  as a refusal naming the un-accounted seam — it does **not** block the marker write. Fail-closing
  and real-entry seam accounting (the corrective ceremony weight, brief-less scopes) are the
  attested deferred calibration frontier.
- Resolves the level. Under `--level drydock` the package's contract must be a readable file
  inside the project (exit 1 otherwise); `--level hangar` refuses `--contract`. Under
  safe mode `gzkit.mx.checkpoint` demotes every guard outside `gate5_invariants` to
  advisory, as the hangar does (operator ruling 2026-10-17); the marker also suspends
  ceremony, and the awareness banner names the contract every turn.
- Mints a fresh MX session id, independent of the harness session, which each `/clear`
  replaces, and claims the `mx-session` lock held by that id (RP-12 rulings 3 and 149);
  the hung tags and the lease are the MX session's until `gz mx exit` ends it.
- Writes the marker file (`.gzkit/mx.json`) with `session_id`, `opened_at`, `reason`,
  `attestor`, `inspection_scope`, `level`, `contract` and `rts`; the awareness banner names
  the package every turn.
- Writes one `mx_session_opened` ledger event carrying those fields with the level as `mode`, binding the marker to
  the ledger (anti-contrivance: a hand-created marker with no matching ledger event is void).
- Emits a success message with `session_id`, `attestor`, the contract under safe mode, and `rts`.

## Exit Codes

| Code | Meaning |
|------|---------|
| 0 | Hangar opened successfully |
| 1 | Validation failure: empty input, an unknown `--rts`, hangar already active, or concurrent entry |
| 2 | Usage error (no `--rts`) or system/IO error |
| 3 | Policy breach: the package has closed or backs another opening, or its specification and the level disagree |

## Examples

<!-- gz-validate-skip: command-shape -->
```bash
# A scheduled C check, its package written first
gz mx rts new --slug c-check --why "The scheduled C check." --check C
gz mx enter --rts RTS-0002-c-check --reason "scheduled C check" --attestor g0 --scope ADR-0.0.74

# Safe mode, under an incident's package, its contract read from the record
gz mx enter --level drydock --rts RTS-0001-harbor-pilotage --reason "harbor pilotage" --attestor g0
```

Observed in a scratch project holding `RTS-0001-harbor-pilotage` (a contract) and
`RTS-0002-c-check` (check level C):

```console
$ uv run gz mx enter --reason "harbor pilotage" --attestor g0
BLOCKERS: gz mx enter: error: the following arguments are required: --rts
$ uv run gz mx enter --rts RTS-0002 --level drydock --reason "harbor pilotage" --attestor g0
ERROR: RTS-0002-c-check names check level C, not a contract; the drydock opens
under an incident's package, its contract the specification (W32; contract §
Rulings of 2026-12-10, act 4 decisions 4 and 6; GHI #1303).
$ uv run gz mx enter --rts RTS-0001 --level drydock --reason "harbor pilotage" --attestor g0
airlock-IN (diagnostic): deferred — no brief-bearing scope to account
(brief-less DECLARE frontier).
Safe mode opened. session_id=5f49350e-0376-4893-99bd-b32b180d51ef, attestor=g0,
contract=docs/governance/harbor-contract.md, rts=RTS-0001-harbor-pilotage
```

## Related

- [`gz mx`](mx.md) — MX mode command group overview
- [`gz mx rts new`](mx-rts-new.md) — write the return to service package an opening serves
- ADR-0.0.74: MX Mode — Maintenance Hangar (design and decision record)
