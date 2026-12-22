# SPEC (draft): The Operator Addendum

**Date:** 2026-12-19
**Status:** Draft specification, awaiting admission. A dated record of the read-only design
assessment of 2026-12-19 (operator, verbatim: *"Hold it as a dated design record"*). Nothing here
is built. The addendum's work package starts only after the operator admits its outcome.
**Route:** this drydock, as the one outcome of the harbor pilotage contract's § Mandate item 9,
an accepted departure from its *"does not populate them"* (amended 2026-12-20, contract § Rulings
of 2026-12-20; operator, verbatim: *"Choose A. Amend the contract for this one outcome and record
the specific departure from the drydock’s “does not populate” rule."*). RP-11's work needed to admit
an outcome comes first; the operator then admits this outcome, and its one work package follows.
Not a repair through a GHI. *Amended 2026-12-20*: booked as the sea trial's new work, open to
revision when the drydock's repairs are done (contract § Rulings of 2026-12-20, *Finishing the drydock*;
operator, verbatim: *"Yes, apply the amendment to the contract"*).
**Route history:** held on 2026-12-19 for normal operations, once outcomes can be admitted
(operator, verbatim: *"A. Hold implementation for normal operations, once outcomes can be admitted.
Keep the assessed design available for feature intake at that point. I’m not selecting it as the
sea trial or routing it as a repair."*); superseded on 2026-12-20 by the route above (operator,
verbatim: *"I want the Operator Addendum during drydock."*, then *"Keep my earlier hold in the
spec’s history."*).
**Becomes:** at admission, the Markdown specification of this outcome, for the operator's approval
(`docs/governance/ieee/requirements-model.md` § 13.6).
**Strengthens:** `gz-session-handoff`, `gz handoff resume`, `gz handoff decide`.
**Code references:** as of commit `87e8f0cb80e6ce5f466ce4b72c9e2a978d92765f`; re-read them at
intake, since the code moves.

## 1. The problem

The operator reviews a handoff after the session that wrote it, directly or in the Workshop, and
may then have direction about the next move. Today that direction has no home that reaches the
next session without the operator repeating it, and none that keeps the agent's report and
recommendations as written beside it. The handoff is written once by `gz handoff create`; resume
reads only the document; and `gz handoff decide` books the operator's words only in the resumed
session, where nothing reads them back.

## 2. The sequence

1. The agent finishes its work and writes the normal handoff, with its own assessment and
   recommended next steps. It has no reason to expect an addendum, and authoring is unchanged.
2. The operator reviews the handoff. When they have direction to add, their exact words are
   recorded against that handoff, which stays as written.
3. The next session resumes, read-only:
   - with no addendum for the selected handoff, exactly as today: no prompt, no extra check, no
     delay the operator sees;
   - with one, the agent reads it beside its original recommendations, names each material
     difference that affects the next move, and asks the operator to confirm.
4. The operator confirms through the existing `gz handoff decide`. The addendum alone grants no
   standing authorization.

## 3. The design

**Carrier: a ledger event.** The operator's direction is one ledger event, written through a `gz`
verb, keyed to the handoff's path and carrying:

- the operator's words, verbatim;
- the handoff's SHA-256 at the moment the direction is recorded, computed by the tool from the file
  with CRLF normalized to LF, so a checkout that converts line endings does not read as a change.

The verb refuses unless the path names the handoff a resume would select now. The handoff file is
never written to.

**Corrections.** A correction is a new event. The latest entry for a handoff is effective; earlier
entries stay in the ledger as history. Each entry carries the digest of the handoff as it stood when
that entry was recorded, so recording again is never refused for a changed text: the new entry covers
the text as it now stands (*corrected 2026-12-22*, § 9). A correction recorded after the operator
confirms is new direction and needs a new confirmation.

**Resume, read-only.**

- `gz handoff resume` shows the effective addendum directly beside the numbered next steps,
  labelled as the operator's direction (verbatim), advisory until confirmed; notes how many earlier
  entries exist; and prints whether the handoff is unchanged since the direction was recorded. Its
  `--json` output lists every entry, oldest first.
- The session-start text is cut from the end at `ADVISEMENT_CHAR_BUDGET` (`src/gzkit/session_start.py:72`,
  `:128`). With an addendum, the identity block at its top, which survives the cut, says one is
  present and advisory and names `uv run gz handoff resume` or the handoff's path for the full
  view; the addendum sits above the advised steps; a cut names the same pointer.

**Confirmation.** The operator confirms through `gz handoff decide`, its flags unchanged, with
`--set-aside` for each advised step the direction overrides. Before booking, the agent re-reads the
effective addendum; if it differs from what was shown, the agent presents the correction and asks
for fresh confirmation. For a handoff with an addendum, `decide` refuses `proceed` when the file no
longer matches the digest of the entry in effect, until direction is recorded on the text as it now
stands; `hold`, `pause` and `revert` authorize no work and are always booked (*corrected
2026-12-22*, § 9). The confirmed entry is the effective one at booking,
readable from the ledger's order, so the decision event needs no new field.

**Without an addendum, nothing changes.** Each surface is held unchanged by a test:

| Surface | How it stays unchanged |
|---|---|
| `gz handoff create` | No new flag is needed for the normal handoff; output is unchanged |
| Validation | No new section exists, so no rule applies |
| `gz handoff resume` and the session-start text | The addendum lines render only when an entry exists |
| `gz handoff resume --json` | No key is added for a handoff without an entry; a plain default field would add one to every dump, and `exclude_none` would also drop the `turnover` key printed today |
| `gz handoff decide` | No new requirement and no new event key |

The only cost is an internal ledger read: about 14 ms on a 1.48 s resume (measured on 2026-12-19
against a 32 MB, 21,787-line ledger; a record, not a budget).

## 4. The digest guarantee

The digest detects changes to the handoff made after the direction in effect was recorded. Resume
reports them, and `decide` refuses `proceed` when one is found. It does not establish what the
operator was shown before then: whether the text reviewed in the Workshop or in the agent's chat
return matched the file, or that the full text was presented.

Lineage and booking by path are a separate guarantee: they show that the direction and the
confirmation name the right document (`booking_targets_the_armed_handoff`,
`src/gzkit/handoff_resume_gate.py:141`). The decision event records the path, the words, the
decision, the set-aside steps and the session, and no content (`src/gzkit/events.py:1582`).

## 5. First-version scope

In scope: the event, the verb that records it, resume's read-only display, `decide`'s digest
refusal, and the procedural recheck before booking (operator, verbatim: *"I accept a procedural
recheck for the first version."*).

Out of scope: a presentation event recording what resume showed, and atomic binding of the
confirmation to the entry shown (*"Leave a presentation event and atomic confirmation binding
outside this scope."*). Without a presentation event the tooling cannot know which entry was
shown, so catching a correction made after presentation rests on the recheck.

## 6. Carriers assessed and set aside

- **A linked successor** written by `gz handoff create --continues-from`. While the hangar is open
  it cannot copy the reviewed report as written: `create` refuses an authored Shift Turnover and
  composes a new one at the successor's own timestamp (`src/gzkit/handoff_api.py:1236`, `:1271`).
  It also becomes the newest handoff, so the confirmation would name a copy rather than the text
  reviewed, and it duplicates seven sections and the picture to carry a few lines.
- **A section added to the handoff in place.** It changes the handoff the operator asked to keep
  intact. A hand-added section also passes validation unseen: `_render_document` writes only the
  sections it names (`src/gzkit/handoff_api.py:398`), resume parses none other, and the body-wide
  placeholder scan (`src/gzkit/handoff_validation.py:149`) would refuse the operator's own `...`,
  `TODO` or `TBD`.
- **`[operator-ruled]` in Decisions Made.** Resume shows it as authority and `create` books it into
  the settled-rulings store (`_own_settled_rulings`, `src/gzkit/handoff_api.py:760`), which is
  standing authority, the opposite of an advisory direction.
- **A file beside the handoff.** Cheapest when absent (one file check), but unvalidated, and the
  handoff scanners, the corpus validator and archive would each have to learn a new file class.

## 7. Rulings still open, deferred until the feature is taken up

1. **The new ledger event type.** Widening a closed set needs a recorded ruling, cited in the commit
   that adds it (`.gzkit/rules/models.md` § Closed sets).
2. **The CLI change.** A new `gz handoff` subcommand, its name to be ruled, plus the behavior
   changes to `gz handoff resume` and `gz handoff decide`. Heavy lane, with the seven obligations a
   new subcommand carries (`.gzkit/rules/cli.md` § New Subcommand).
3. **The outcome's specification.** This document, approved at admission.

## 8. Where an implementation would land

- `src/gzkit/events.py` and `src/gzkit/ledger_events.py`: the event model and its builder.
- `src/gzkit/governance/trust_audits/events.py` and `src/gzkit/ontology/corpus.py`: the event's
  classification (waived as session provenance, as `handoff_resume_decided` is) and the event list.
- `src/gzkit/cli/parser_handoff.py` and `src/gzkit/commands/handoff.py`: the new subcommand,
  resume's display and `decide`'s refusal.
- `src/gzkit/handoff_api.py`: the entries on `ResumeResult`, with a serializer that omits the key
  when there are none.
- `src/gzkit/session_start.py`: the identity lines, the placement above the steps, the cut's pointer.
- `.gzkit/skills/gz-session-handoff/SKILL.md`: the RESUME step that names material differences and
  rechecks before booking.
- Manpages under `docs/user/manpages/` for the new subcommand, `handoff-resume.md` and
  `handoff-decide.md`.

Tests to extend: `tests/governance/test_handoff_api.py` (`TestResumeCarriesEveryNextStep`),
`tests/test_handoff_cli.py` (`TestHandoffResume`, `TestHandoffDecideRendering`),
`tests/governance/test_handoff_resume_gate.py` (`BookingIsCoupledToTheArmedHandoffTests`) and
`tests/governance/test_session_start.py`, each with the no-addendum case shown unchanged and the
three cases the commission asked evidence for: ordinary resume, resume with an addendum, and a
correction before confirmation.

## 9. Rulings of 2026-12-19

Given in this session. Most of the operator's messages arrived as pasted text and are marked so;
the rest are the operator's direct words.

- Advisory on resume (direct): *"Keep the Operator Addendum advisory on resume. It carries my
  direction for the next move, and I can confirm it in the resumed session without repeating it.
  Record that confirmation through the existing gz handoff decide route. The presence of the
  addendum alone grants no standing authorization."*
- Resume read-only (pasted): *"Choose B. Keep gz handoff resume read-only."* and *"A digest
  comparison can detect a change from the supplied digest. It does not establish that the full
  text was presented to me. Leave a presentation event out of the first version."*
- The sequence (pasted): *"Finish your work and write your normal handoff, including your own
  assessment and recommended next steps. At that point, you have no reason to expect an
  addendum."* and *"If there is no addendum, resume exactly as you do today. An absent addendum
  requires no prompt, extra check, or delay."*
- The carrier and corrections (pasted): *"Prefer the ledger event as the carrier for design
  purposes."* and *"If I correct an addendum, show the latest one as effective and preserve the
  prior entry in history. Describe the digest guarantee as detecting changes since the direction
  was recorded. It does not establish what I was shown before then."*
- Correction after presentation (pasted): *"If the addendum changes after you show it to me, show
  me the correction and ask me to confirm again. The addendum itself grants no authorization."*
- First-version scope (pasted): *"I accept a procedural recheck for the first version. Before
  booking confirmation, re-read the effective addendum. If it differs from what you showed me,
  present the correction and ask for fresh confirmation. Check for changes to the handoff itself
  using its recorded digest. Leave a presentation event and atomic confirmation binding outside
  this scope."*
- Route (direct): *"A. Hold implementation for normal operations, once outcomes can be admitted.
  Keep the assessed design available for feature intake at that point. I’m not selecting it as the
  sea trial or routing it as a repair. Defer the event-type and CLI rulings until we take up the
  feature. No implementation now."*
- Holding form (direct): *"Hold it as a dated design record"*, after asking *"the "pool" isn't the
  same thing it once was, what pool is meant?"*: a pool entry is now a draft feature package
  (`FP-nnnn-<slug>`, requirements model § 13, W71), which the tree cannot yet write, and the
  legacy `ADR-pool` file form awaits conversion under GHI #1435.

### Rulings of 2026-12-22

- A changed handoff (direct): the operator asked of the refusal of every decision on a changed
  handoff, *"this seems odd"* and *"this prohibits the workshop?"*, then ruled *"yes, admit the
  revised REQ and correct the spec"*. As designed, a handoff edited after direction was recorded took
  neither a correction nor any decision. Recording again now covers the text as it stands, and only
  `proceed` waits for it (`REQ-0017-changed-handoff-needs-fresh-direction`).

## 10. Evidence of the assessment

Throwaway probes run against the real functions on 2026-12-19, outside the repository, and not kept:

- a section named Operator Addendum was dropped by `create_handoff`, passed
  `validate_handoff_document`, and was refused when it held `TODO` or a bare ellipsis;
- `resume_handoff` and the session-start text carried no trace of it;
- a successor written with `continues_from` left its predecessor byte-identical, was selected by
  resume over a newer session-exit bookmark, and was the only path `decide` would book against;
- after the successor was edited, `booking_targets_the_armed_handoff` still accepted it, which
  shows that booking binds to the path and not the content.
