<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# RP-4 specification — release detached from the ADR

> Named `RO-4` until 2026-11-03; `RP-4` replaces it in live text and `RO-4` stays its alias (contract § Rulings of 2026-11-03). The dated rulings below keep the name they were written with.


**2026-10-25. Status: specified; every open question ruled the same day.** Operator: **g0**. Repair order RO-4 of the [harbor pilotage drydock](harbor-pilotage-candidate-2026-10-15.md#repair-orders), serving version. Sequenced after RO-5 ([its specification](harbor-ro5-work-packages.md)), because the Release Package ships work packages, and after RO-11 ([its specification](harbor-ro11-intake.md); amended 2026-10-30, operator: *"A"*), because its packages reference outcome codes.

## Already ruled in the record

- Operator, 2026-10-16: *"adrs are not releases"*. 2026-10-17: *"We're not sunsetting ADRs. They've got to stop driving release"*.
- R2 (2026-10-17): *"Gate 5 stays per work package with a release attestation on top"*. R3: *"the Release Package is the plan and the ledger release record the shipped claim, `gz-release` subsumes `gz-patch-release`"*.
- Q-08 (`ieee/OPEN-QUESTIONS.md`, ruled 2026-09-22): *"`version_sync` stops deriving the package version from an ADR identifier. The missing `kind` guard is repairable immediately and independently"*.
- Q-10 (ruled 2026-09-22): the release record is *"a ledger release record: an L2 event asserting the approved content of a version"*.
- Requirements model § 7: *"The release target is Release Package membership, mutable through a `gz` verb that books a ledger event; a slip changes membership and nothing else. `released_in` derives from the ledger release record and never changes"*; *"The Release Package says which outcomes advance in a version"*; *"No version appears in any outcome, work package or REQ id"*.

## Rulings of 2026-10-25

1. **A Release Package lives in `data/catalog/releases.json`, edited only through `gz` verbs** (selection *"A"*) that book each membership change to the ledger. This amends the contract's § The Release Package, which named one Markdown document per version under `docs/design/releases/`.

2. **One `release_recorded` event for every release** (selection *"A"*): the version, its Release Package members, the closed work packages and issues that delivered them (amended 2026-10-29, ruling 6) and the R2 release attestation. Past `patch_release_event` rows stay as history, read as the same claim; none are written after.
3. **`gz closeout` is keyed to a Release Package, settled by the row** (*"`gz closeout` keyed to a Release Package"*, witness *"a dry-run closeout keyed to an empty Release Package"*): `gz closeout <version>` is the release ceremony, ending in `release_recorded`; per-package Gate 5 lives in the work-package close (RO-5 ruling 5); the `gz-release` skill drives it and subsumes `gz-patch-release` (R3).

<!-- gz-validate-skip: command-shape -->
4. **The version is the operator's, with a floor and a recommendation** (operator: *"A & C together"*): the operator sets it on the Release Package; the verb refuses a number below what the members require (any delivery outcome needs at least a minor bump; only `runtime`-eligible repairs allow a patch); `gz release pressure` recommends. This replaces `check_version_sync`'s ADR-derived target. **Semver rule** (operator, verbatim: *"release packages drive semver and semver rules. prd drives major, release package drives minor, ghi pressure drives patch. confirm."*): a major bump requires a PRD version change and nothing else allows one (as `GovZero/releases/README.md:41` already holds); a minor bump is a Release Package of delivery work; a patch is driven by GHI pressure over `runtime` repairs. `gz release pressure` reads GHIs and recommends a patch only (operator, verbatim: *"let the gz pressure tool work with ghis for patch..."*); a minor comes from a Release Package and a major from the PRD, neither from the pressure reading.
5. **RO-4 carries GHI #1248**, the pressure verb and its data file included, as a consequence of ruling 4 (and RO-5 ruling 2: a repair order carries its issues).

6. **Members are work packages and their issues** (selection *"A"*; *amended 2026-10-29*: the plan's members are outcomes and repair packages, and `release_recorded` names the closed work packages and issues that delivered them, operator *"a"*, the contract's § Rulings of 2026-10-29): delivery and repair packages; legacy ADR work is not a member and is not backfilled, with ADR-0.35.0 the one exception (2026-10-29: its twenty items' outcomes are members, the eleven attested carrying their attestations as legacy evidence). **Flagged for review:** RO-8 ruling 1 makes the 0.35.0 Release Package *"the sum of that adr's obpis"*, attested ones included; the operator will reconcile the two when reviewing requirements and Release Packages *"VERY CAREFULLY"*. *Reconciled 2026-10-29* (operator, verbatim *"A"*; the contract's § Rulings of 2026-10-29, and RO-8's page, ruling 1): the exception above is that reconciliation, the outcomes of all twenty items members, the eleven attested carrying their attestations as legacy evidence; the flag is closed (noted 2026-12-10).
7. **The `release_package.md` template retires, settled by rulings 1 and 6:** the package is a catalog record, not a document, and its members are outcomes and repair packages, not REQ states (model § 7; amended 2026-10-29).

## Change order of 2026-10-30

8. **RO-4 lands the feature package's store and its value attestation** (operator, verbatim: *"yes, it blocks; RO-4 owns it"*; the contract's § Rulings of 2026-10-30). The feature package is the mADR's successor from [the four-records R&D](../rnd/four-records.md): a list of catalog outcomes, each in at most one feature package, plus the story of why they belong together; no version, release, order or prerequisite field. A human attests its value delivered at the release package's or the work package's attestation, not in a ceremony of its own. It blocks return to service because RO-8's first act at civil rule turns ADR-0.35.0, an mADR, into the 0.35.0 release package. The store's place and form, and the verbs and event names, are structural questions the contractor stops on.

## Ruling of 2026-11-27

9. **A work order checks the state of its Release Package** (operator, verbatim: *"we used to release a new minor version after each obpi. now, we'll have release packages. this means that a work order (the new obpi) needs to check to see the state of the release package. i know this is part of a doctor pass for inconsstencies in exiting files, but the drydock we are currently in is meant to move forward to new structural arrangements."*; booked on the operator's selection *"Amend the RP-4 spec (Recommended)"*). The work order is the OBPI's successor, and its record lands with RP-12 (contract § Rulings of 2026-11-03). Rulings 1 to 3 key the release to the Release Package. This ruling adds the order's side: the order reads the package's state. What it reads, at which point in the order's lifecycle and through which verb are structural questions the contractor stops on. The legacy text it replaces still stands: `gz-adr-closeout-ceremony` Step 8 and Ceremony Rule 10, and `gz-patch-release` § Hand-over from closeout, describe the minor release that followed an ADR closeout. GHI #1396 (`650f5cf16`, 2026-11-27) only made those two skills agree with each other in that model, and tranche 4 retires them.

## Tranches (for the contractor)

The contractor stops and waits on every structural question; the names of new verbs and events are among them.

1. **Store and events.** `data/catalog/releases.json` and its schema (version, members as outcomes and repair packages, state); the membership verb booking each change to the ledger; `release_recorded` (ruling 2) with the version, the closed work packages and issues that delivered the members, and the release attestation.
<!-- gz-validate-skip: command-shape -->
2. **Version.** `version_sync` stops deriving from the ADR id (`version_sync.py:18`, Q-08) and `closeout.py:557-563` stops bumping from it; the floor rule (ruling 4); `gz release pressure` and its data file (GHI #1248).
3. **Closeout.** `gz closeout <version>` (ruling 3), its dry run against an empty Release Package, the release attestation (R2), ending in `release_recorded`. The work order's check of its Release Package's state (ruling 9) is built with RP-12's work order record.
4. **Skills and canon.** `gz-release` subsuming `gz-patch-release` (R3); `gz validate --version-release` reading release records; the ADR-as-carrier text retired with retention maps in `GovZero/releases/README.md`, `GovZero/adr-lifecycle.md` and the sibling `patch-release.md`, `minor-release.md` and `major-release.md`; the template retired (ruling 7); the safe-mode doctrine's § The Release Package and `doctrine-merge.md` Part 0's Release Package term, which still name a Markdown document per version, corrected to ruling 1 (moved here from RO-6).

## Restoration (RO-4's list-of-discrepancies lines)

Each tranche adds a § List of discrepancies line for what it disconnects, reroutes or changes: at least the tests of `version_sync` and `closeout`, the `--version-release` audit and its manifests, and the `gz-patch-release` flow until `gz-release` replaces it. RO-4 closes when those lines are cleared.

## Witness

`gz validate --version-release`; a dry-run `gz closeout` keyed to an empty Release Package (the row's).

## Current state (research of 2026-10-25)

Nothing of RO-4 has landed. `version_sync.py:18` derives the version from the ADR id and `closeout.py:557-563` bumps it; `patch_release_event` (`ledger_events.py:919`) is the only release event; `gz closeout` is keyed to the ADR (`closeout.py:665`); `gz validate --version-release` reads pyproject, tags and manifests; GHI #1248 is open; the ADR-as-carrier text stands in `GovZero/releases/README.md:39-43` and `GovZero/adr-lifecycle.md:227-277`.

## External evidence (discussion only)

From the October 2026 competitor radar (MOVE-116; operator grill ruling, 2026-10-26: *"Discussion with RO-4 (Recommended)"*). adrkit keeps each ADR to one decision, apart from any work package (59 records in its first three months; `artifacts/reports/competitor-radar/scans/2026-10.json`). RO-4 detaches release from the ADR; adrkit shows the end state, where the decision record also stands apart from the work. This is discussion only: it changes no RO-4 ruling or tranche, and nothing is routed until RO-4 has settled the release split.

## Revision of 2026-12-07 (W35)

W35's contract amendment, ratified 2026-12-07 (operator, verbatim: *"yes, ratified"*; the contract's
[§ Rulings of 2026-12-07](harbor-pilotage-candidate-2026-10-15.md#rulings-of-2026-12-07); the dated record
[`drydock-w35-amendment.md`](drydock-w35-amendment.md) § C). A revision, W27's rung; its ledger event is
booked when this package is minted. The taxonomy's word rules apply to this page's live text (*level*,
the noun *run*, the noun *block*, *package* and *freeze* never bare; bare *order* the order level; W26,
W53 to W58, W81, W83). The dated rulings above keep their words; this section is their forward note.

New scope:

- the Release Package's identifier `GZ-<maj>.<min>.<patch>-<slug>`, `GZ-<version>` resolving; `RP-` is
  the repair package's alone; git's `vX.Y.Z` tag stays (W78);
- the feature-package store holding `draft` `FP-nnnn-<slug>` records with their `ADR-pool.<slug>`
  alias, a package leaving draft when every listed outcome is admitted (W71, W73, W74);
- the value attestation as its own named act closing a feature package, not Gate 5 (W36);
- the amendment's release ride-along (W42); the template's `REQ-C0000` retiring with the template
  (W1, W24).

Corrections: *change order* reads *revision* (W27), so § Change order of 2026-10-30 is RP-4's revision of
2026-10-30. Ruling 9's *work order* stands: the drydock's construction now has work orders (W80).
