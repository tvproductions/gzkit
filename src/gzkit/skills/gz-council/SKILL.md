---
name: gz-council
persona: main-session
description: Use to run a design council round — open one question, prompt the Fable, Astra and Gemini seats, compare their answers and record the operator's decision.
category: governance-infrastructure
lifecycle_state: active
disable-model-invocation: true
owner: gzkit-governance
last_reviewed: 2026-12-12
model: opus
metadata:
  skill-version: "1.0.0"
---

# gz-council

## Purpose

The design council is the operator's board of directors and advisory council for gzkit. Its charter is `docs/rnd/design-council/README.md`; read it before every step below. The council advises. The operator decides. The main session carries out what the operator decides, under the normal rules of this repository.

This skill runs the mechanics of one round. A round takes one question, the three seats answer it independently, and the operator then takes one small step or makes one decision and sees it through to the end.

## Layout

```
docs/rnd/design-council/
├── README.md                       charter and seat duties
└── rounds/
    ├── TEMPLATE/question.md
    ├── TEMPLATE/decision.md
    └── NNNN-<slug>/
        ├── question.md             the operator's question
        ├── fable.md                Fable seat's answer
        ├── astra.md                Astra seat's answer
        ├── gemini.md               Gemini seat's answer
        └── decision.md             the operator's decision
```

A round is **open** from the time its `question.md` exists until its `decision.md` has a filled-in "Seen through" section.

## Boundaries

- Council work writes only under `docs/rnd/design-council/`. It opens no OBPI, pipeline, work package, repair order or GHI, writes no ledger event and changes no rule.
- Pass the operator's words through unchanged into `question.md` and `decision.md`.
- Do not answer the round's question yourself, and do not draft the decision. Present the seats' answers and let the operator rule.
- Carrying out a decision is ordinary work under `AGENTS.md`, done after the round, and only when the operator says so.

## Step 1: Status

List `docs/rnd/design-council/rounds/`. For the latest round, report:

- its number and title;
- which of `fable.md`, `astra.md` and `gemini.md` exist;
- whether `decision.md` exists and whether its "Seen through" section is filled in.

## Step 2: Open a round

1. If a round is open, stop. Name it and its state, and ask the operator to see its decision through or drop it first (charter, § A round, step 4).
2. Take the next four-digit number. Ask the operator for a short slug if the question does not suggest one.
3. Copy `rounds/TEMPLATE/question.md` to `rounds/NNNN-<slug>/question.md`. Fill in the date, the title, the operator's question verbatim, and "Why now" in the operator's words. List under "Context the seats should read" only files the operator names or agrees to.
4. Show the operator the complete `question.md` and get his approval before committing.

## Step 3: Prompt the seats

Print one ready-to-paste prompt per seat, from the charter's § Starting a seat, with the round folder and seat filled in. The operator runs the Astra and Gemini seats in their own tools.

The operator may ask the main session to run the Fable seat. Then dispatch one subagent on the Fable model with only that seat's prompt, so it starts with a fresh context and cannot see this conversation. Its answer goes to `fable.md` like any other seat's.

## Step 4: Compare the answers

Do not read any seat's answer until all three files exist, or until the operator says to go ahead without one.

1. Read every answer in full.
2. Check a sample of each seat's factual claims against the files and commits it cites. Report any claim that does not hold.
3. Present the answers to the operator one item at a time, in this order: where the seats agree, where they disagree, and each seat's "For the owner's attention" note. Quote the passages you discuss.
4. Where the operator must choose, give lettered choices, state plainly what is being asked, and mark the one you would take and why.

## Step 5: Record the decision

Copy `rounds/TEMPLATE/decision.md` into the round folder. Record the operator's decision and reasons verbatim. Leave "Seen through" empty. Show the operator the complete file before committing.

## Step 6: Close the round

When the operator says the decision is done or dropped, fill in "Seen through" with the date and what happened, in his words. The next round may now open.

## Commits

Commit council files through the repository's normal commit path. One round may take several commits: question, answers, decision, close.

## Mode Contract

The council is an advisory process, not a control: it gates nothing and blocks nothing. It is on at the operational condition, at the hangar level and at the drydock level. It needs no MEL entry and no self-test, because no work depends on its state.

## Terminal state

The skill ends when the step the operator asked for is done: a status report, an opened round, printed seat prompts, a comparison, a recorded decision or a closed round. It does not carry out the decision.
