---
name: gz-mx
persona: main-session
description: Use to open or exit the MX hangar or safe mode, or to check which mode is open.
category: agent-operations
lifecycle_state: active
owner: gzkit-governance
last_reviewed: 2026-12-18
model: haiku
gz_command: mx
metadata:
  skill-version: "1.17.0"
---

# gz mx

## Overview

The MX Maintenance Hangar lets the operator repair governance surfaces that
the guards themselves protect. While the hangar is open, most governance
guards drop to advisory so repair work can proceed without the checked-in
surfaces blocking the repair itself. The floor NEVER drops: `gate5_invariants` by
name, and every guard pinned `CRITICAL` by level (`.gzkit/rules/mx-mode.md`
§ Opting a guard into the floor names them). In the hangar the PRIME DIRECTIVE
binds in full (ownership — "fix what you know AND what you find").

The same marker carries a second mode. **Safe mode** is the toggle
(GHI #1244): OBPI initiation and brief ceremony are suspended under a written
contract, every guard outside the floor drops to advisory as in the hangar, and the banner names the contract each
turn. Gate 5, the ledger through `gz` verbs, operator PII, the secret scan, no removal
of a control, and lint with the fast static checks bind. Of the PRIME DIRECTIVE only
trackability binds: *fix immediately* waits for the exit, except the lint and
fast-static debt each task sweeps (`mx-mode.md` § PRIME DIRECTIVE binds the entire
session, ruling 2026-10-25).

**Out of service is one state** (ruled 2026-11-03,
`docs/governance/safe-mode-doctrine.md` § Out of service and the four levels): hangar and
drydock are synonyms, and the alarm test decides whether work needs the flag at all. Work done
with every alarm on stays on the line. Every opening has a **return to service package**: the
contract for an incident, the generated package for a scheduled C or D check. Return to service
is the operator's act at that package's close, apart from each order's Gate 5.

The operator rules entry, exit and lease renewal; the agent performs each through this skill on
the operator's word (W47, `docs/governance/drydock-taxonomy.md` § 9). The skill invokes `gz mx`;
nobody shells out to `gz mx enter` or `gz mx exit` directly. The operator never types the verb:
entry and exit are the skill's steps below, and an instruction that hands the
operator a raw `gz mx` command is a defect in the surface that gave it.

## When to Use

- **Entering the hangar** — governance repair session needs to begin; guards
  need to go advisory so you can fix the surfaces they protect
- **Checking hangar status** — confirming whether the hangar is currently
  open mid-session
- **Renewing the lease** — resuming a session whose lease ran out, with the work
  not done; the session stays open and no guard runs
- **Clean exit** — repair is complete; re-enforce all guards at full strength
- **Entering safe mode** — the operator has written a contract that says what the
  mode suspends, what still binds, what each act records and how the mode exits
- **Exiting safe mode** — the contract's exit legs are met; the skill reads them
  before the hard gate runs
- **Writing or binding a return to service package** — an opening needs its
  `RTS-` record, packages join it, or a session opened before the requirement is
  bound to it once, on the operator's word

## Workflow

1. **Open the hangar**
   ```bash
   uv run gz mx enter --rts <RTS-id> --reason "<why>" --attestor g0 [--scope ADR-X.Y.Z ...]
   ```
   Creates `.gzkit/mx.json` marker. Most governance guards drop to advisory. `--rts`,
   `--reason` and `--attestor` are required; the attestor is the operator, never an agent.
   Before entry, confirm with the operator which return to service package this opening
   serves; the hangar opens under a check level's (§ The return to service package; GHI #1303).

2. **Perform the repair**
   Work on the governance surfaces that needed fixing. Gate 5 invariants and
   the PRIME DIRECTIVE still bind — guards drop to advisory so you can repair
   governance itself, not so defects can be deferred.

3. **Close the hangar: return to service**
   ```bash
   uv run gz mx exit --attestor g0 --operator-text "<the operator's exact words>"
   ```
   Removes `.gzkit/mx.json` marker. Every guard re-runs at full strength;
   exit is a hard gate (all guards must pass before exit succeeds). The exit is return to
   service, the operator's act (RP-12 rulings 32 and 224): you run it, relaying the
   operator's words through `--operator-text` unchanged, and never run it without them
   (ruling 227); the verb records them on `mx_session_closed`, refuses blank words, and
   refuses a call stamped as a subagent's.

## Workflow — safe mode (GHI #1244)

1. **Confirm the contract before anything is written.** The operator names the contract
   document, written from `.gzkit/templates/safe_mode_contract.md` under
   `docs/governance/safe-mode-doctrine.md` (first instance:
   `docs/governance/harbor-pilotage-candidate-2026-10-15.md`). The skill
   reads it and confirms it carries § Authority (whose word opened the mode), § Purpose,
   § The general arrangement (the target structure, drawn), § What is suspended and what
   is not, § Mandate, § Records (one commit per task with its `Task:` trailer), § Repair orders (the
   repair packages, each naming the band it serves) and § Exit (structural conditions, each with a witness). A contract missing any
   of these is reported and the mode is not entered.

2. **Enter safe mode**
   ```bash
   uv run gz mx enter --level drydock --rts <RTS-id> --reason "<why>" --attestor g0
   ```
   Same marker, `level: drydock`, bound to its `mx_session_opened` event. The contract is the
   incident's package's, read from its record; the verb refuses a package naming a check
   level, a `--contract` the package does not name, a missing or outside contract, and a
   contract under `--level hangar`. From this turn
   the banner names the contract; guards outside the floor are advisory until the exit.
   The entry event pins the contract: its SHA-256 and the bodies of § What is suspended
   and § Exit. Each commit that edits the contract while the session is open books
   `mx_contract_amended`, so the ledger always says which version is in force.

3. **Work the repair packages under the contract.** Each task is one commit with its
   `Task:` trailer, and the maintenance record takes one `ENT-` entry per task; the
   passage log is a closed dated record (W37, W50). The ledger is written only through `gz`
   verbs; no control is removed.

   **Renew the lease when a session resumes past it** (GHI #1261). The orientation
   announces an expired lease; renewal is the operator's call and one command:
   ```bash
   uv run gz mx renew --attestor g0
   ```
   Lease-only: no guard runs, the marker stays, debt keeps aging; a lease that ran out is
   booked expired first and announced, and the MX session id holds the renewed lock
   (RP-12 rulings 3 and 149). Never exit and re-enter to renew; the exit is for the
   drydock's end.

4. **Read the exit before leaving.** The skill reads the contract's § Exit conditions
   and its open packages (the orientation's drydock block once GHI #1245 lands; until
   then each witness re-run) and names any condition not met or package still open. The
   handback's ratification (the contract's § The handback) follows the exit's re-run and is not read here
   (W48). Any other unmet condition stops here: the exit is not attempted, and the operator
   decides whether it is waived by a recorded ruling or worked.

5. **Exit through the hard gate, on the operator's word**
   ```bash
   uv run gz mx exit --attestor g0 --operator-text "<the operator's exact words>"
   ```
   Every guard re-runs at full strength with the marker held (marked `exiting`), and the
   enter-to-exit log is rendered for the operator. Ruled (W48): the marker stays held after the
   re-run, the session drafts the handback (step 6), and the operator's ratification, the
   return-to-service words, closes the flag. **The verb has not caught up:** until RP-0 builds
   W48, `gz mx exit` still writes `mx_session_closed` and removes the marker at once, so the
   handback follows the exit as before. The log is the maintenance record's view: the session's entries
   by order with their landing commits, then every commit no entry accounts for as
   unrecorded work; review it before signing (`docs/user/manpages/mx-exit.md`). A red guard,
   or a record that cannot be read, puts the marker back and refuses. A session past
   its lease is announced, booked as `mx_session_lease_expired`, and never blocks exit.

6. **Hand back.** The contract's handback amendment (§ The handback: every blocking line
   cleared, every other line transferred to its holder, each order closed through Gate 5 and
   each package by the operator's close or carried open into civil rule as the holder of its lines
   due by a named event, the maintenance record carried, the suspended rules restored) is drafted by the session and ratified by the operator. The ratification is the
   return-to-service words, the return to service package's closing event; it closes the flag,
   and civil rule resumes on it, not on the exit (W32, W48).

   The handback takes the form of a **transfer of custody**. It enumerates three
   categories: every open discrepancy on the list of discrepancies, every departure from
   specification the session accepted, and each deferred action with its new holder. State
   an empty category as *none*. Silence is not *none*: a category left out is a defect in
   the handback. Draw the enumeration from the list of discrepancies and the work package
   log, its sources; the handback is not a third copy of them (`docs/rnd/contractor-kit.md`,
   decision C12 and its correction, which replaces *punch list* with *list of
   discrepancies*; operator: *"A"*). No verb checks the enumeration against its sources
   yet. RP-12 ruling 33 specifies it and it is not built: the drafting verb will compose the
   three categories from their sources, and refuse an enumeration that does not match them.
   Until it lands the check is the operator's ratification.

## Example

```bash
# Enter the hangar under a scheduled check's package to repair a drifted OBPI brief
uv run gz mx enter --rts RTS-0002-c-check --reason "repair a drifted OBPI brief" --attestor g0

# Perform repair work (briefs, rules, docs)
# ...

# Exit — guards re-enforce; exit fails if any guard is still red
uv run gz mx exit --attestor g0 --operator-text "return it to service"
```

Safe mode, as the skill runs it for the operator:

```bash
# Step 2 — enter under the drydock's package, the pilotage contract its specification
uv run gz mx enter --level drydock --rts RTS-0001-harbor-pilotage --reason "harbor pilotage" --attestor g0

# Steps 3 and 4 — repair packages under § Records; § Exit read before leaving

# Step 5 — exit through the hard gate, on the operator's words
uv run gz mx exit --attestor g0 --operator-text "return it to service"
```

## The return to service package

Every opening of the flag has a return to service package, `RTS-nnnn-<slug>` (W32): a
record in `data/catalog/return_to_service.json` naming why the vessel is out of service,
its specification (the contract for an incident, the check level C or D for a scheduled
check) and the work and repair packages it carries. Its opening, binding and close live in
the ledger (contract § Rulings of 2026-12-10, act 4, operator *"A"* to each decision).

```bash
uv run gz mx rts new --slug <slug> --why "<why>" --contract <contract path> [--carry <package>]
uv run gz mx rts carry <RTS-id> <package-id> ...
uv run gz mx rts bind <RTS-id> --attestor g0 --operator-text "<the operator's exact words>"
```

`new` writes the next record; `carry` adds packages, add-only, refusing one another open
package carries. `bind` is the operator's act, run on their word: it books
`mx_session_bound` once, for the session opened before entry required a package, and
refuses a subagent's call (RP-12 ruling 225).

## Repairing the marker

The banner may read `MX MARKER UNREADABLE` or `MX MARKER UNBOUND`. Nothing is lowered then: every
guard is at full strength. When a session should be open, the operator authorizes the repair:

```bash
uv run gz mx repair --attestor g0
```

It rewrites the marker from the one session the ledger keeps open, or removes a marker no session
backs, and books `mx_marker_repaired`. A healthy marker is left alone, and two open sessions refuse.
Commit the repaired marker, since the condition belongs to the repository.

## Repairing a ledger row

The ledger is the one governance surface hangar mode can never make writable:
`AGENTS.md` § Behavior Rules forbids hand-writing it, and that prohibition is what makes
it trustworthy. A row recorded in error is therefore repaired *forward*, and
the repair is available inside or outside the hangar.

`gz ledger correct` appends one corrective action naming the prior row by its
`(event, id, ts)` triple — the ledger has no per-row id, because `id` carries
the artifact rather than the event. `gz ledger corrections` is the census of
what is currently in force.

```bash
# Review the exact target first; nothing is written
uv run gz ledger correct \
  --subject-event pipeline_launched \
  --subject-id OBPI-0.35.0-08-remember-post-append-advisory \
  --subject-ts 2026-08-23T13:12:21.832251+00:00 \
  --disposition void --cause agent-error \
  --reason "pipeline launched without operator initiation" \
  --attestor g0 --dry-run

# What is corrected right now
uv run gz ledger corrections
```

Three dispositions: `void` (the row records something that was not true — no
reader may count it), `discharged` (the row was true and its condition has
since been resolved — it leaves the liveness reading but stays evidence), and
`reinstated` (undo a prior correction). Operator-gated: `--attestor` and
`--reason` fail closed when empty, on the same terms as `gz obpi repudiate`.

## Constraints

- The operator rules; the agent performs through the skill on the operator's word; the skill
  invokes `gz mx`; nobody shells out, and no surface hands the operator a raw `gz mx` command
- Safe mode is entered only under a contract that carries § Authority, § Purpose, § The
  general arrangement, § What is suspended, § Mandate, § Records, § Repair orders and
  § Exit; exit is attempted only after § Exit and § Repair orders are read
- The floor binds throughout the session; the PRIME DIRECTIVE binds in full in the hangar and as trackability in safe mode
- Exit is a hard gate — do not attempt exit while any line graded *blocks return to service* stays open; the handback transfers every other open discrepancy, departure and deferred action to its holder (`.gzkit/rules/mx-mode.md`)
- See `.gzkit/rules/mx-mode.md` for the binding agent rule for hangar sessions
