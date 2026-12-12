# /gz-council

Run one round of the design council: open a question, prompt the three seats, compare
their answers and record your decision.

---

## Purpose

The design council is your board of directors and advisory council for gzkit. Its charter
is `docs/rnd/design-council/README.md`, which the built site excludes. The council
advises and you decide. `/gz-council` runs the mechanics of one round: one question, the
Fable, Astra and Gemini seats each answering it independently, then one small step or one
decision from you that is seen through to the end before the next round opens.

## When to Use

Invoke it when you want to put a question to the council, check where the current round
stands, prompt the seats, compare their answers, record your decision or close a round.
A design question whose outcome is not yet known and that needs routing to gzkit's
artifacts belongs to [`/gz-rnd`](gz-rnd.md) instead.

The skill is operator-invoked only (`disable-model-invocation: true`); an agent never
starts a round by itself.

## What to Expect

The skill does the one step you ask for and stops:

- **Status.** The latest round's number and title, which seat answers exist, and whether
  its decision exists and has been seen through.
- **Open a round.** Refused while another round is open. Otherwise the next four-digit
  round folder, with `question.md` filled in from your words; you approve it before it
  is committed.
- **Prompt the seats.** One ready-to-paste prompt per seat. You run Astra and Gemini in
  their own tools; on your word the main session runs the Fable seat as a subagent with a
  fresh context.
- **Compare the answers.** Read only once all three answers exist, or you say to go ahead
  without one. Factual claims are spot-checked against the files and commits they cite,
  then presented one item at a time: agreement, disagreement, and each seat's note for
  you, with lettered choices where you must choose.
- **Record the decision.** Your decision and reasons, verbatim, in `decision.md`, shown
  to you before it is committed. "Seen through" stays empty.
- **Close the round.** "Seen through" filled in with the date and what happened, in your
  words.

Council work writes only under `docs/rnd/design-council/`. It opens no OBPI, pipeline,
work package, repair order or GHI, writes no ledger event and changes no rule. The main
session never answers the question or drafts the decision itself, and carrying out a
decision is ordinary work done afterwards on your say-so. The council gates and blocks
nothing, so it runs at every operating level, the hangar and the drydock included.

## Invocation

```text
/gz-council
/gz-council <step>
```

| Argument / Flag | Required | Description |
|-----------------|----------|-------------|
| step | no | `status`, `open`, `prompt`, `compare`, `decide` or `close`; otherwise the skill reports status |

## Supporting Files

| File | Role | Read/Write |
|------|------|------------|
| `.gzkit/skills/gz-council/SKILL.md` | Canonical skill contract | Read |
| `docs/rnd/design-council/README.md` | Charter and seat duties | Read |
| `docs/rnd/design-council/rounds/TEMPLATE/` | Question and decision templates | Read |
| `docs/rnd/design-council/rounds/NNNN-<slug>/` | One round's question, seat answers and decision | Write |

## Related Skills and Commands

| Related | Relationship |
|---------|-------------|
| [`/gz-rnd`](gz-rnd.md) | Governed R&D that routes exploratory findings to gzkit's artifacts |
| [`/gz-design`](gz-design.md) | Where a decision that needs an ADR goes once you start one |
| [`/gz-session-handoff`](gz-session-handoff.md) | Carries an open round across sessions |
