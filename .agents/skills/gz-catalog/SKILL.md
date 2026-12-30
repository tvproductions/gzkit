---
name: gz-catalog
persona: main-session
description: Use on the operator's word to write a capability, admit an outcome, add a REQ, edit a record, move, reopen or withdraw an outcome or approve its specification through gz catalog.
category: governance-infrastructure
lifecycle_state: active
disable-model-invocation: true
owner: gzkit-governance
last_reviewed: 2026-12-28
metadata:
  skill-version: "0.8.0"
model: haiku
---

# gz-catalog

Write the requirements catalog with `gz catalog`: its capability records with
`gz catalog capability`, its outcomes with `gz catalog admit` and
their further REQs with `gz catalog req`, a change to either with `gz catalog edit`
(REQ-0024), an outcome's moves with `gz catalog transition`, its reopening with
`gz catalog reopen` (REQ-0026), its withdrawal with `gz catalog withdraw` (REQ-0027) and
its specification's approval with `gz catalog approve` (`docs/governance/RP-0011-intake.md`).

## When

Each verb runs on the operator's word, never to make another call pass.

- A capability is written when its first real outcome needs it: the entry verb
  refuses an outcome under a capability that has no record, so a mistyped code at
  admission cannot create one.
- An outcome is admitted when the operator names it, with its REQs or with none; its
  specification's approval later needs at least one REQ (operator, 2026-12-20).

## Procedure

### Write a capability

1. Take the family, the name and the one-sentence scope from the operator, verbatim.
   The family is one of the legend's codes in `data/catalog/families.json`.
2. Write the record. The code is minted, never typed: the family's code and its next
   number, a retired code never reused.

   ```bash
   uv run gz catalog capability --family <FAM> --name "<name>" --scope "<one sentence>"
   ```

3. Read the minted code from the confirmation and report it to the operator. Exit 1
   means the family is not in the legend or a catalog store is missing; exit 3 means a
   capability rule refused the record or the store already breaks one. Each writes nothing;
   the message names the recovery.

### Admit an outcome

1. Take from the operator the capability, the statement, the owner, the door and its
   record, and the modules, verbatim; and each REQ's statement, criteria, kind and
   significance, written into a JSON draft file (`docs/user/manpages/catalog-admit.md`
   names its fields).
2. Admit it. The `OUT-` id, the code and each `REQ-` id are minted, never typed; the
   ledger is booked before the store is written.

   ```bash
   uv run gz catalog admit --capability <CAP> --slug <slug> --statement "<text>" \
     --owner <owner> --source <door>:<record> --module <path> [--reqs <file.json>]
   ```

3. Report the minted ids. Exit 3 names what refused the admission and writes nothing. When
   the message says the admission is booked and the store write failed, finish it:

   ```bash
   uv run gz catalog admit --resume <OUT-id>
   ```

   Each save books its finish and, for the outside-change check, a row before and after each file
   it writes; a failed one lacks its last rows, and its resume books them.
   A resume restores exactly what the ledger admitted or stops; when it stops, put the
   incomplete admission to the operator. Never finish it by hand-writing records, and never
   finalize it with fewer REQs than were admitted. When several records are missing together,
   run the resumes `uv run gz validate --catalog` names, in its order.

### Add a REQ to an admitted outcome

1. Take the REQ's statement, criteria, kind and significance from the operator, verbatim.
2. Admit it; its id is minted, and it is booked before it is written.

   ```bash
   uv run gz catalog req --outcome <OUT-id> --slug <slug> --statement "<obligation>" \
     --criterion "<state>|<outcome>|<evidence>" --kind <kind>
   ```

3. When the message says the admission is booked and the store write failed, finish it with
   `uv run gz catalog req --resume <REQ-id>`; when it stops, put it to the operator. A REQ
   added to an approved outcome leaves the approval stale until the operator renews it.

### Edit a record

Every change to an outcome, a catalog REQ or a repair REQ goes through this verb; a hand edit
fails `uv run gz validate --catalog`.

1. Take the new content from the operator, and who approved it. If the obligation changes,
   stop: that is a new REQ carrying `--supersedes`, never an edit.
2. Edit one field. Repeat `--value` for each entry of a list or criterion, which together
   replace the ones held; `--clear` empties a list or optional field.

   ```bash
   uv run gz catalog edit <OUT-id|REQ-id> --field <field> --value "<content>" \
     --editor <who> --approver <who>
   ```

3. Exit 3 names what refused it: a field no edit changes, with its route; the finding the
   content would cause; an outcome whose approval could not be renewed; or a lock, as below. An edit to an
   approved outcome's statement or REQ set leaves its renewal due, as below. When the message
   says the edit is booked and the store write failed, never edit again; finish it:

   ```bash
   uv run gz catalog edit <OUT-id|REQ-id> --resume
   ```

   It writes the booked form or stops. When it stops, put the content it names to the operator
   to restore.

A lock (REQ-0025) means work is judged against the record: a freeze or a landed close binds the
requirement, or its outcome is withdrawn. Report what the refusal names and stop; closing the
order or package does not unlock it.

Only a reopening, the operator's act, opens a bound catalog REQ, or the `statement`, `modules`
and `user_facing` of the outcome it is in, as below.

A bound repair REQ never opens: a change to it is a new REQ, on the operator's word, with
`uv run gz wp req new <WP-id> --supersedes <REQ-id>`.

### Reopen an outcome

The operator reopens; the agent records it, on their words alone, the attestor always the human
(`g0`). Take from them which bound REQs change and why.

```bash
uv run gz catalog reopen <OUT-id> --req <REQ-id> [--req <REQ-id>] --reason "<why>" \
  --attestor g0 --operator-text "<the operator's words>"
```

The outcome returns to `designing` and owes a new approval. Only the REQs named and the
outcome's own locked fields unlock, once no open order or package holds them; the next freeze
locks them again. Then make each change with `gz catalog edit`. Exit 3 names what refused it,
a withdrawn outcome, another outcome's REQ or one nothing binds, and books nothing.

### Withdraw an outcome

The operator withdraws; the agent records it, on their words alone, the attestor always the human
(`g0`). It is terminal: nothing brings the outcome back.

```bash
uv run gz catalog withdraw <OUT-id> --attestor g0 --operator-text "<the operator's words>"
```

Exit 3 names what refused it. An open package naming the outcome closes first, its orders before
it; closing them withdraws nothing. An outcome ever released is never withdrawn: retiring it is
a new outcome. When the message says the withdrawal is booked and the store write failed, run
`uv run gz catalog withdraw <OUT-id> --resume`, which asks for no words.

### Move an outcome

Pass the operator's words, verbatim, as the move's evidence. This verb moves an admitted
outcome into `designing`, `blocked` or `deferred`, or back to a side state's origin; the
refusal names the writer of any other state.

```bash
uv run gz catalog transition <OUT-id> --to designing --operator-text "<the operator's words>"
```

### Approve a specification

The operator approves; the agent records it. Run it only on the operator's words, the
attestor always the human (`g0`), never an agent.

1. Confirm the specification is committed under `docs/design/outcomes/` and the outcome
   holds at least one REQ.
2. Book the approval with the operator's words, verbatim. The first approval moves the
   outcome into `specified`; a changed REQ set or document is renewed the same way.

   ```bash
   uv run gz catalog approve <OUT-id> --specification docs/design/outcomes/<file>.md \
     --attestor g0 --operator-text "<the operator's words>"
   ```

3. When the message says the approval is booked and the field was not written, run
   `uv run gz catalog approve <OUT-id> --resume`; it asks for no words.

## Ends

The skill ends when the record is written or the outcome admitted, or the call is refused
with nothing booked or written. It does not edit or retire a capability, or
move an outcome into a state another path books.
