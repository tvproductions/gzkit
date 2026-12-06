# gz handoff create

Author a handoff, fail-closed through the validation gate (ADR-0.0.65).

---

## Overview

`gz handoff create` authors a handoff document and routes it through the
fail-closed `validate_handoff_document` gate (`gzkit.handoff_api.create_handoff`)
before it is written. This is the ADR-0.0.65 § Decision #3 contract: handoff
authoring goes through the validation gate instead of hand-written markdown.

Each of the seven required sections is filled by its own flag. **All seven must be
populated**: a section left unsupplied renders as an empty heading, and the gate
refuses an empty required section (GHI #692). On **any** validation violation
nothing is written and the verb exits 1 — the refusal is the correct behavior. On
success the document is written to `.gzkit/handoffs/` and its path is reported.

Until GHI #692, only `--decisions` and `--summary` existed while seven sections
were required, so the default invocation emitted five empty headings — and
`validate_handoff_document` checked that each heading was *present*, never that it
carried a body. The result passed. Four handoffs authored that way are frozen in
`data/handoff_section_grandfather.json` (shrink-only); they preserve no context
despite having passed the gate.

---

## Usage

```
gz handoff create --slug SLUG --agent AGENT --decisions TEXT [--adr ADR]
                  [--summary TEXT] [--context TEXT] [--next-steps TEXT]
                  [--pending TEXT] [--verification TEXT] [--evidence TEXT]
                  [--tactical TEXT] [--operational TEXT] [--strategic TEXT]
                  [--branch BRANCH] [--obpi OBPI]
                  [--continues-from REF] ... [--session-id ID]
                  [--settled RULING] ... [--turnover-note NOTE] ...
                  [--mode {CREATE,RESUME,CHECKPOINT}] [--json]
```

### Options

| Option | Description |
|--------|-------------|
| `--adr ADR` | Parent ADR id, `ADR-X.Y.Z`. Omit for work with no parent ADR — a design session, triage pass, or GHI burndown (GHI #709). When supplied it must match the format. |
| `--slug SLUG` | Filename slug for the handoff (required). |
| `--agent AGENT` | Authoring agent identity (required). |
| `--decisions TEXT` | `Decisions Made` section body (required). Lead each entry with `[operator-ruled]` or `[agent-chose]` — see § Decision attribution. |
| `--summary TEXT` | `Current State Summary` section body. |
| `--context TEXT` | `Important Context` section body. |
| `--next-steps TEXT` | `Immediate Next Steps` section body. |
| `--pending TEXT` | `Pending Work / Open Loops` section body. |
| `--verification TEXT` | `Verification Checklist` section body. |
| `--evidence TEXT` | `Evidence / Artifacts` section body. Backtick-quoted paths must exist in committed state. |
| `--tactical TEXT` | The picture, tactical: what are we doing now, and what is next? See § The picture. |
| `--operational TEXT` | The picture, operational: how is the work sequenced, and what is in the way? |
| `--strategic TEXT` | The picture, strategic: what are we building, and why this way? |
| `--branch BRANCH` | Branch name (default: current git branch). |
| `--obpi OBPI` | OBPI id this handoff scopes to. |
| `--continues-from REF` | Prior handoff reference (chain link). **Repeatable** — repeat it to collapse a forked chain, and the successor inherits the settled rulings of *every* named ancestor, deduplicated (GHI #790). A single ref is written to frontmatter as a scalar, so existing documents keep their shape; the list form appears only on a genuine merge. Omitting it in a directory that already holds handoffs makes this handoff a chain root inheriting **zero** settled rulings — the command warns and names the newest candidate (GHI #717). |
| `--session-id ID` | Session id. |
| `--settled RULING` | Seat a late settled ruling (repeatable); unions with the carried entries. See § `--settled`. |
| `--turnover-note NOTE` | A note written after the entries of the composed `Shift Turnover` (repeatable). Refused outside the hangar, where no turnover is composed. See § Shift Turnover. |
| `--mode {CREATE,RESUME,CHECKPOINT}` | Register-entry class (default `CREATE`). `CHECKPOINT` is a **mid-flight bookmark** — see § Checkpoint mode. |
| `--json` | Emit `{"path": "..."}` instead of the human path line. |

Only `--decisions` is argparse-required; the other six section flags are enforced
by the validation gate, so their absence is a refusal with every empty section
named at once rather than one error at a time.

Mode `CREATE` also refuses without all three picture flags, and every mode refuses
a picture with one or two levels; this check runs at the verb, before the gate.

Every section flag is **repeatable**: each occurrence adds one line to its section,
in the order given, so `--decisions "- [operator-ruled] …" --decisions "- [agent-chose] …"`
writes both entries. Before 2026-10-18 a repeated flag kept only its last value,
which silently dropped five operator rulings from a handoff.

---

## Checkpoint mode (GHI #756)

`--mode CHECKPOINT` writes a **mid-flight bookmark**: the session captures its
state without departing. Use it when you want the record updated but the work is
not over — before a long verification run, at a `/clear` boundary inside a
multi-task session, or whenever the next reader would otherwise inherit a stale
"Immediate Next Steps".

A checkpoint is a full session handoff — all seven sections are still required
and still validated. What differs is what it *means*:

| Mode | Meaning | Satisfies token surrender? |
|------|---------|:--------------------------:|
| `CREATE` | Departure notice — the session is concluding | yes |
| `RESUME` | Departure notice authored on resume | yes |
| `CHECKPOINT` | Mid-flight bookmark — the session continues | **no** |

The distinction is mechanical, not advisory. A session writing a checkpoint
still holds its work lock, so `gz obpi lock release` will **not** accept one as
the register entry — token-block discipline § Sub-Invariant 5 is unrelaxed
(`find_exchange_for_release` skips checkpoints; `gz validate
--lock-exchange-coupling` is the ledger-replay backstop). No session handoff
surrenders a token: complete the OBPI (`gz obpi complete`) or use
`gz obpi lock release --abandon <category>:<reason>`.

```bash
uv run gz handoff create --mode CHECKPOINT --slug midflight-bookmark --agent g0 \
  --summary "Verification run started; 3 of 7 REQs covered." \
  --context "The lock is still held; this is a bookmark, not a departure." \
  --decisions "- [agent-chose] Bookmarked before the long verification run." \
  --next-steps "1. Read the run log, then continue REQ-04." \
  --pending "The verification run itself." \
  --verification "uv run gz check" \
  --evidence "\`.gzkit/ledger.jsonl\` — the claim event for the held lock."
```

---

## Shift Turnover (RP-12 rulings 19, 287 and 298)

While the hangar is open, read from the ledger as it stood at the handoff's timestamp
(an `mx_session_opened` row not yet closed by an `mx_session_closed` row, whatever the
`.gzkit/mx.json` marker says, the same predicate the replay judges by), every handoff
this verb writes, `CHECKPOINT` included, carries a `Shift Turnover` section **composed by construction** from three
views of the ledger as it stood at the handoff's timestamp: the tags hung and not
cleared with their holder, the findings awaiting buy-back (the open inspector's lines),
and the orders from commencement to close with the stops holding each. Each entry is
led by its id in backticks; an empty view reads `- none`. Outside the hangar the
section is not written.

The turnover is never authored: a supplied `Shift Turnover` body is refused, and so is
a `Shift Turnover` heading written inside any other section, in any spelling a reader
could take for it (any level or case, any whitespace, closing hashes). Both are refused
outside the hangar too, so no handoff can carry a second turnover a reader would take
for the one handed over, and no entry can be removed by hand. The author's notes ride
after the entries through `--turnover-note`, each written on one line, as is every
entry, so free text cannot write a heading or an entry. A ledger the views cannot read
refuses the write, naming the view; nothing is written.

Every write reads the ledger to decide whether it owes a turnover, with or without a
hangar, so a ledger that cannot say whether a session was open at the handoff's
timestamp refuses the write, in any project: a tag, session or correction row whose
`ts` no instant places, a line the ledger cannot read, or a `--timestamp` that does not
parse. The refusal names the void that clears the row; a ledger that does not exist
refuses nothing (RP-12 rulings 298 and 300).

A hangar handoff whose turnover omits a tag hung when it was written, edited by hand or
never composed, fails `gz check`'s `Handoff turnover replay` step, which the open hangar
never demotes. Restore the composed turnover from the commit that wrote it, or move the
handoff aside with `gz handoff archive --handoff` (RP-12 rulings 19, 291 and 295).

Rendered from this repository's ledger on 2026-12-04, with one note:

```markdown
## Shift Turnover

Composed from the ledger as it stood at 2026-12-04T10:34:47+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

Notes:
- Open O7 task 3 next.
```

## Settled-citation annotation

Every GHI cited in a **prospective** section is resolved against live issue state
at authoring time. A closed one is annotated `[settled]` in place, so a handoff
cannot be *written* naming a settled issue as open work.

Two sections are in scope, and only two:

| Section | In scope | Why |
|---|---|---|
| `Immediate Next Steps` | yes | names what the next session should pull |
| `Pending Work / Open Loops` | yes | parks work for a future session — the longest-lived place a stale citation hides |
| every other section | no | retrospective; a closed GHI there is the correct record of what the traversal did |

Sections are typed by tense. Annotating a retrospective mention would falsify the
archive, so `Current State Summary`, `Evidence / Artifacts`, `Decisions Made`, and
`Settled Rulings` are never touched.

Given these sections, with `#768` open and `#708` / `#573` closed:

```markdown
## Immediate Next Steps

1. Give GHI #768 a remedy; rule on #708 [settled] first.

## Pending Work / Open Loops

1. GHI #573 [settled] is still open and needs a TDD redo.

## Current State Summary

Reopened and closed GHI #708 this session.
```

`#768` is untouched (open), both closed citations are marked, and the
retrospective mention of `#708` is left alone.

**It annotates; it never refuses.** Citing and depending are different claims and
nothing can tell them apart — a step may name a closed GHI as provenance rather
than as a precondition. The mark reports the citation and leaves the conclusion to
the reader, the same contract `gz handoff resume` follows with `CITES SETTLED`.

**Only `settled` marks.** An unresolvable reference — `gh` absent,
unauthenticated, or offline — is `unknown`, which is missing evidence rather than
evidence of a closed issue, and is never annotated. A missing `gh` latches the
lookup off after one failed call, so offline authoring costs one subprocess, not
one per citation. Re-authoring an already-annotated section does not double-mark.

This closes the authoring arm of the check `gz handoff resume` has performed on
the reading side since GHI #696. Previously a stale citation had to be written
first and caught later — and only if the next session read the flag.

---

## Decision attribution and settled rulings (GHI #696)

Lead each `--decisions` entry with `[operator-ruled]` or `[agent-chose]`. Matching
is case- and spacing-tolerant. An unmarked entry parses as **unattributed**: it is
never promoted to a ruling nor demoted to a preference, and it does **not** carry
forward — so an unmarked operator ruling is a ruling the next session will
re-argue.

The attribution drives a self-populating channel. `create_handoff` composes the
optional `## Settled Rulings` section by construction from the newest predecessor:
its carried entries plus its `[operator-ruled]` decisions, de-duplicated. A ruling
booked once keeps arriving, so it is never re-filed as an open loop and
re-adjudicated. The document's own `[operator-ruled]` decisions are booked into
`.gzkit/handoffs/rulings.jsonl` when it is written (GHI #1000), so they are
searchable with `gz handoff rulings --search` before any successor exists.
**In the normal case you do not touch this section at all.**

```bash
uv run gz handoff create --adr ADR-0.0.65 --slug tier-close --agent g0 \
  --decisions "- [operator-ruled] Defer #641 to Movement IV.
- [agent-chose] Reused the lane-aware helper rather than masking in context." \
  ...
```

The successor handoff then carries, without anyone authoring it:

```markdown
## Settled Rulings

- Defer #641 to Movement IV.
```

`Settled Rulings` is deliberately **not** a required section: the
`handoff-documents` gate validates every post-cutover entry in `.gzkit/handoffs/`,
so making it required would fail the entire existing corpus.

### `--settled` — seating a late ruling

Composition happens at authoring time, so a ruling the operator issues **after** a
session's handoff is already committed has no home in that handoff. The next
handoff is the only seat, and `--settled` is it (repeatable):

```bash
uv run gz handoff create --adr ADR-0.0.65 --slug next-session --agent g0 \
  --settled "Reframe #580 to truncation survival." \
  --decisions "- [agent-chose] Resumed the tier." \
  ...
```

`--settled` **unions** with the carried set — it never replaces it. Carried entries
render first (oldest-booked-first reads as a history), then newly seated ones,
de-duplicated on text so re-seating an already-carried ruling is a no-op.

Replacing rather than unioning would drop every ruling booked before the late one,
turning the settled channel into a fresh instance of the decay it exists to stop.
That was a real defect in the first cut of this feature; the union is pinned by
`test_author_supplied_ruling_does_not_drop_carried_rulings`.

The flag is an escape hatch for a timing gap, not part of the normal flow. If you
find yourself passing it routinely, the rulings are arriving outside the handoff
cycle and belong in a durable ruling store — campaign Movement D box 3
(`ruling_issued` / `ruling_superseded` typed events, with this section as a
rendered projection).

---

## The picture

A `CREATE` handoff carries `## The Picture`, written to the operator in plain
language, in the order the operator reads it (operator, 2026-11-28: *"left to
right: tactical | operational | strategic"*). The section leads the document, and
`gz handoff resume` prints it after the computed position. Each level answers one
question; its horizon is a scope guide (`docs/design/briefs/SPEC-session-handoff-picture.md` § 3):

| Level | The question it answers | Scope guide |
|---|---|---|
| Tactical | What are we doing now, and what is next? | this session |
| Operational | How is the work sequenced, and what is in the way? | the next release, loosely |
| Strategic | What are we building, and why this way? | the next major release |

`CHECKPOINT` and `RESUME` may carry a picture and need not. The mechanical
writers, the session-exit bookmark and the token block's exchange records, author
none. The check witnesses presence only: whether a picture reads well is the
operator's judgment.

---

## Example

All seven sections and the picture supplied — the document is written under the
canonical store:

```bash
uv run gz handoff create --slug my-work --agent g0 \
  --summary "Landed the create-side section flags." \
  --context "The gate refuses empty sections as of GHI #692." \
  --decisions "- [agent-chose] Chose the adapter approach." \
  --next-steps "1. Run uv run gz check." \
  --pending "None." \
  --verification "uv run gz check" \
  --evidence "The ledger completion receipt." \
  --tactical "Landed the section flags; the tests pass." \
  --operational "The adapter work is done; review is next." \
  --strategic "Handoffs carry continuity for 1.0."
```

Observed output (2026-11-28):

```
.gzkit/handoffs/20261128T113817Z-my-work.md
```

Omitting the picture in mode `CREATE` is refused before the gate, and nothing is
written:

```
Refusing to write handoff: the picture lacks --tactical, --operational,
--strategic. A CREATE handoff carries all three levels, tactical, operational
and strategic, and no handoff carries part of one
(docs/design/briefs/SPEC-session-handoff-picture.md § 3). Write each level in
plain language for the operator, then re-run `uv run gz handoff create` with all
three flags.
```

Omitting the six non-required section flags is fail-closed — nothing is written,
the verb exits 1, and every empty section is named at once:

```bash
uv run gz handoff create --slug hollow --agent g0 \
  --decisions "- [agent-chose] Chose the adapter approach." \
  --tactical t --operational o --strategic s
```

```
Refusing to write handoff: Refusing to write invalid handoff; violations: Empty
required section: Current State Summary; Empty required section: Important
Context; Empty required section: Immediate Next Steps; Empty required section:
Pending Work / Open Loops; Empty required section: Verification Checklist; Empty
required section: Evidence / Artifacts
```

A malformed frontmatter value is refused the same way:

```bash
uv run gz handoff create --adr ADR-BOGUS --slug x --agent g0 --decisions "d" \
  --tactical t --operational o --strategic s
```

```
Refusing to write handoff: Refusing to write invalid handoff; violations: ...
```

---

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | Handoff validated and written; path reported. |
| 1 | Validation refusal (nothing written) or a user/config error. |
