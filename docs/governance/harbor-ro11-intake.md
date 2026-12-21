<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# RP-11 specification — intake

> Named `RO-11` until 2026-11-03; `RP-11` replaces it in live text and `RO-11` stays its alias (contract § Rulings of 2026-11-03). The dated rulings below keep the name they were written with.


**2026-10-30. Status: specified; drafted by the agent unasked, its open points ruled one at a time, and the page and its tranches accepted by the operator the same day (*"yes"*).** Operator: **g0**. Repair order RO-11 of the [harbor pilotage drydock](harbor-pilotage-candidate-2026-10-15.md#repair-orders), serving the catalog. Sequenced after RO-12 and before RO-4 (operator: *"A"*), because RO-4's release and feature packages reference outcome codes this order settles. The rulings are quoted in full in the contract's § Rulings of 2026-10-29 and § Rulings of 2026-10-30.

## Scope

Intake is one act. Operator, verbatim: *"yes, it is just admitting/registering a new requirement into the requirements catalog, nothing more."* Admission is on the operator's word (*"yes, admission is on my word"*) and is separate from work selection, which is the Release Package's rule. What happens to an outcome after it enters, editing before the freeze, moves, reopening and withdrawal, is RO-5's by the change order of 2026-10-30.

The pool stays a store of intentions, and draining it stays on demand (*"A + B. A for design, B for execution"*). One entry is brought down by admitting its outcomes, each naming the entry as its `source`, and then writing the feature package that carries its story, in RO-4's store. The first admission through the pool door changes the entry's `status:` to `Pulled` (ruling 8); the mark means bringing it down has begun, not that it has finished.

## Rulings

<!-- gz-validate-skip: command-shape -->
1. **The entry verb is `gz catalog admit`** (operator: *"A"*). It creates a queued outcome with its `source`, `modules` and REQs and books `outcome_transitioned` for `queued`, the intake edge's witness. `gz catalog` is also the home of RO-5's verbs after entry and of the capability records.
2. **The five doors are the allowed values of `source`:** a pool entry, an R&D disposition, a deferred finding, the operator's word, an accepted ADR. `gz validate --catalog` refuses an outcome that names none (operator: *"yes, require the source"*).
3. **Exactly three levels, enforced** (operator: *"A"*, 2026-10-29): family, capability, outcome. An outcome's code has one dotted part, `SES1.4`; a bare capability code is not an outcome, and a fourth level is refused.
4. **Family codes are a fixed three letters** (operator: *"three"*), and the eleven are `AIR`, `SES`, `CTL`, `MNT`, `PKG`, `DEC`, `RQW`, `GAT`, `ATT`, `LED` and `QUA` (operator: *"yes, those eleven"*). The pattern is `^[A-Z]{3}[1-9][0-9]*\.[1-9][0-9]*$`.
5. **RO-11 lands the capability records, the tightened pattern and the re-coded legend** (operator: *"a"*). A capability is a named grouping with a scope and never carries work (§ Rulings of 2026-10-29).
6. **Capability records live in `data/catalog/capabilities.json`** (operator: *"A"*), one file for the kind, extending RO-3's layout. The store lands empty (operator: *"a"*); each capability is created when its first real outcome needs it, at civil rule.
<!-- gz-validate-skip: command-shape -->
7. **A capability is written by `gz catalog capability`** on the operator's word, taking a name and a scope (operator: *"A"*, twice), so a mistyped code at admission cannot create one; the entry verb refuses an outcome under a capability that has no record, and `gz validate --catalog` refuses one on the stored data (operator: *"a"*).

<!-- gz-validate-skip: command-shape -->
8. **The pull is marked by the verb** (operator: *"A"*): the first `gz catalog admit` through the pool door changes the entry's `status:` to `Pulled`.

## Tranches (for the contractor)

The contractor stops and waits on every structural question; the names of new verbs and events are among them.

1. **The code.** `OUTCOME_CODE_PATTERN` and `Family.code` in `src/gzkit/models/catalog.py`, with the schemas regenerated from them; the family lookup at `src/gzkit/governance/trust_audits/catalog.py:114`, which reads `o.code[0]`; `data/catalog/families.json` re-coded; the tests in `tests/governance/test_catalog.py` and the sample codes in `tests/test_id_resolver.py`.
2. **The records.** `capabilities.json`, its model and schema; `gz validate --catalog` refusing an outcome whose capability has no record; the outcome's `source` and `modules` fields.
<!-- gz-validate-skip: command-shape -->
3. **The verbs.** `gz catalog admit` and `gz catalog capability`, their manpages, the `Pulled` value in the pool `status:` vocabulary, and the `queued` writer in `src/gzkit/catalog_ledger.py`.

*Landed 2026-12-18* (the contract's § Rulings of 2026-12-18): the outcome's `source`, `modules`,
record id and specification, and `gz validate --catalog` holding each; the verbs are not yet built.

## Path 1 (2026-12-20)

The first of the five paths that finish the drydock (the contract's § Rulings of 2026-12-20,
*Finishing the drydock*): RP-11's entry verb, the specification approval of requirements model
§ 13.6 and the outcome lifecycle of its correction 4. One independent review closes it. The
operator's words, verbatim, put in one sitting before it started:

- *"gz catalog approve is a reasonable working name."*
- *"Defer verified to Path 3. Use null → queued for first admission only. I'm okay with an
  outcome entering queued with no REQs, provided specification approval requires at least one.
  I approve catalog_req_admitted as the event for adding a REQ."*
- *"The approval recovery is approved as drafted. For admission, make recovery preserve the
  originally authorized outcome and REQ set. If it can't establish what that set was, stop and
  report the incomplete admission. Never finalize it as a zero-REQ admission by default."*

Already settled and built as ruled: the entry verb (ruling 1), the five doors and the source's
shape, the deferred-finding door's condition, the specification's place, and the approval
event's name and fields (the contract's § Rulings of 2026-12-17 and 2026-12-18).

**The verbs.** `gz catalog admit` admits an outcome with its REQs, possibly none; `gz catalog
req` admits one more REQ into an admitted outcome; `gz catalog transition` books `designing`
and the side states; `gz catalog approve` books the approval, and on the first the move into
`specified`. `verified` comes with Path 3, `validated` is derived, `released` comes with Path 5,
and `withdrawn` with RP-5's withdrawal in Path 3.

**Writes and recovery.** Each writer of `outcomes.json` and `reqs.json` reads, checks, books and
writes inside the ledger's one lock, writes record by record (a file staged beside itself and
swapped in, unrelated edits kept), and books only the events not yet booked. The ledger is
written first: the intake carries the outcome record and the REQ ids admitted with it, and each
REQ's `catalog_req_admitted` carries its record; an approval is booked before the
`specification` field. A store write that fails leaves the authorized change on the ledger;
every writer refuses new work while one is unfinished, and `--resume` finishes it from the
ledger, never minting and never booking twice. A recovery that cannot establish the authorized
set, or finds a record held otherwise than admitted while the admission is unfinished, stops and
reports. An admission is finished once every id it authorized stands in the store; record
content after that belongs to the edit and revision rules (the path's review, 2026-12-21).

**Tasks**, each one commit with its `Task:` trailer: 1, the ledger side; 2, `gz catalog admit`,
the shared record writer and lock, and the checks; 3, `gz catalog req`; 4, `gz catalog
transition`; 5, `gz catalog approve`. Path 1 runs as tasks recorded here: the contract's ruling
runs the remaining repairs through the new structure from Path 3.

**Accepted 2026-12-21** (the contract's § Rulings of 2026-12-21; operator, verbatim: *"Accept
Path 1."*). Landed in `663c25126`, `b202666ac`, `3f572b3ea`, `de9684aa6` and `fa654e0a8`, with the
independent review's repairs in `17e817fb6` and `27c4ff382`. The review found one blocking
defect, an admitted record compared to its admission for ever; it was repaired and the
re-review confirmed it. The intake-edge, legend and capability-record lines are cleared. Carried:
the 25 `@covers` findings of the command tests, kept visible until RP-11's REQs for the verbs
are admitted; and the hand-written replacement case, into Path 3 with its verification
criterion. The two unit-tier failures Path 1 caused passed on targeted reruns after the repairs;
the full tier has not been rerun since.

The pool door's `Pulled` mark (ruling 8) is not written: `gz validate --catalog` refuses the
`feature_package` door until RP-4's feature package store exists, so no admission passes through
it yet.

## Restoration (RO-11's list-of-discrepancies lines)

The lines are in the contract's § List of discrepancies under RO-11. Open lines elsewhere that name a family by its letter read through the mapping in § Rulings of 2026-10-30 once tranche 1 lands.

## Mode Contract

`gz catalog capability` (landed 2026-12-20), `gz catalog admit`, `gz catalog req`, `gz catalog transition` and `gz catalog approve` (landed Path 1) and their
user-invoked skill `gz-catalog`, stated here until RP-13 builds the declaration shapes
(`.claude/rules/mode-contract.md`):

- **Behavior:** on at the operational condition, the hangar level and the drydock level alike. Each
  is a store writer, not a guard: it applies the catalog's rules inline before it writes (the
  capability rules, or every check `gz validate --catalog` runs), and no standby level lowers it or
  is lowered by it.
- **MEL entry:** none, since it is not a control a level demotes; the guards whose checks it calls
  (`requirements-catalog`, `requirements-catalog-parentage`) keep their own.
- **Self-test:** their unit tests (`tests/commands/test_catalog_capability.py`,
  `tests/commands/test_catalog_admit.py`, `tests/commands/test_catalog_req.py`, `tests/commands/test_catalog_transition.py`, `tests/commands/test_catalog_approve.py`) and the behave
  scenarios in `features/catalog.feature`.

## Witness

The entry verb's unit tests, run against a temporary catalog with a real pool entry as input; `gz validate --catalog`.

## Revision of 2026-12-07 (W35)

W35's contract amendment, ratified 2026-12-07 (operator, verbatim: *"yes, ratified"*; the contract's
[§ Rulings of 2026-12-07](harbor-pilotage-candidate-2026-10-15.md#rulings-of-2026-12-07); the dated record
[`drydock-w35-amendment.md`](drydock-w35-amendment.md) § C). A revision, W27's rung; its ledger event is
booked when this package is minted. The taxonomy's word rules apply to this page's live text (*level*,
the noun *run*, the noun *block*, *package* and *freeze* never bare; bare *order* the order level; W26,
W53 to W58, W81, W83). The dated rulings above keep their words; this section is their forward note.

New scope:

- intake takes the draft feature package's shape: an entry is `FP-nnnn-<slug>` in `draft` from the
  start with its `ADR-pool.<slug>` alias, and admission changes only its status (W71, W73, W74). This
  replaces § Scope's *"The pool stays a store of intentions"* and ruling 8's `Pulled` mark; the
  conversion of the pool is #1435, at civil rule (W76);
- a parent field on each catalog record, a validator holding each to a record (W3);
- the shipped seed `src/gzkit/catalog_seed.json` re-coded with the store (T8, W33).

Corrections: ruling 3 reads *"exactly three catalog levels"* (W83); *change order* reads *revision*
(W27); *tranche* is retired (requirements model § 13.4), and § Tranches' three rows are run as tasks
under the bootstrap exception of the contract's
[§ Rulings of 2026-12-16](harbor-pilotage-candidate-2026-10-15.md#rulings-of-2026-12-16), each one
commit with an independent review.
