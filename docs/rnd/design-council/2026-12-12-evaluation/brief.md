# Design council brief: steering the future of gzkit

The design council has three seats: Fable, Astra and Gemini. Each seat takes a hard look at gzkit on its own and advises the owner on how to steer its future. Do not read another seat's output before you finish your own. Give your own frank judgment and support it with evidence from the repositories. Do not hedge toward a consensus, and do not soften a finding to spare the owner.

This is an evaluation only. No decision has been made, and this brief assumes no outcome.

## Where to write your output

Write your evaluation to one file in this folder, `docs/rnd/design-council/2026-12-12-evaluation/`, named for your seat:

| Seat   | Output file |
|--------|-------------|
| Fable  | `fable.md`  |
| Astra  | `astra.md`  |
| Gemini | `gemini.md` |

Start the file with this header block, filled in:

```
Seat: <Fable | Astra | Gemini>
Model: <exact model name and version>
Date: <YYYY-MM-DD>
gzkit commit read: <short hash>
gzlite commit read: <short hash>
```

Write to your own file only. Do not edit this brief, another seat's file, or any other file in either repository. Do not run any `gz` command that changes state, and do not open an OBPI, pipeline, work package, repair order or GHI. Do not commit. The owner commits the outputs.

If you cannot write files, return the complete evaluation, header block included, in your reply. The owner will save it to your seat's file.

## Repositories

- gzkit: this repository. If you are not working in a local checkout, read https://github.com/tvproductions/gzkit.
- GZ Lite: https://github.com/tvproductions/gzlite. If a local checkout exists next to this one (`../gzlite`), read that.

Read enough to ground your claims. Start with AGENTS.md, CLAUDE.md, the README and the ROADMAP. Then read the safe-mode contract (`docs/governance/harbor-pilotage-candidate-2026-10-15.md`), `docs/governance/safe-mode-doctrine.md`, the records in `docs/rnd/`, the handoffs in `.gzkit/handoffs/`, and the layout of `src/`, `tests/` and `data/`. Read the git log. Do not run the test suites.

## Context from the owner

- gzkit is a pip-installable governance toolkit for agent-written code. The owner has worked on it daily for about nine months, and Claude Code wrote more than 99% of it. It is stdlib-first and unittest-only, so do not suggest pytest. It has about 15,000 tests.
- The owner built gzkit partly to learn. He says much of its size comes from knowing far more about agents now than when he started.
- gzkit entered safe mode in mid-October 2026 under a written contract that called it temporary. It has been in "dry dock" since October 20. Each change is slow: the full suite reruns, hand-rolled mutation runs execute, and canaries, gates and the safe-mode rules all apply.
- gzkit is partway through a restructure. It is moving from ADRs and OBPIs to a requirements catalog, feature packages, work packages (the old MADRs), work orders (the old OBPIs) and release packages.
- The owner considers the work-order pipeline (formerly the OBPI pipeline) the most valuable part of gzkit. He also values the CMS-style library of instruction components.
- gzkit targets three harnesses: Claude Code, Codex and OpenCode.
- GZ Lite is a younger, lighter framework built on the "superpowers" skills. The owner can build real projects with it, which he has not yet done with gzkit. On December 11 a simple question, "why is upcoming work in work.md and not in a backlog?", exposed an early misalignment in GZ Lite, and he fixed it at low cost. The owner noticed that GZ Lite's misalignments were caught while it was still young, and that gzkit's hardened before anyone reviewed them.
- Unattended (AFK) agent work lives in a separate ecosystem, GZ Factory.
- airlineops is the real project gzkit was built to govern. It is paused.

## Ideas the owner has raised (not decided)

Weigh these. They are not instructions, and you may reject any of them.

- Keep gzkit as a reference "quarry" and carry pieces into a new framework only when a real project needs them.
- Fit a heavier framework to Claude Code only, and fit GZ Lite to Codex only, dropping cross-harness support.
- Move shared pieces into standalone component repositories. Some already exist: gz-utils, gz-assurance, gz-mutation-witness, gz-cartridge and gz-mcp-lsp.
- Use this council to review steering decisions, but not routine changes.

## Your task

Answer A to G, under those letters as headings.

A. **Diagnosis.** What state is gzkit in now, and what causes the slowdown? Name the cause in concrete terms (which rule, which mechanism, which file), not as a general observation. Say what in gzkit works well.

B. **Steering options.** Set out the realistic courses for gzkit's future as lettered options. Include at least these, and add others you find:
   - continue the dry dock to exit under the current contract;
   - cut the dry dock down to a minimum and exit;
   - keep gzkit as a reference and start a new framework;
   - fold gzkit's best parts into GZ Lite.
   For each option, give what it costs, what it keeps, what it loses, and the strongest argument for and against it.

C. **Recommendation.** Which option would you take, and why? Give the first three concrete moves.

D. **What to keep.** Name the five to eight gzkit pieces with the most value, with file paths. Name the pieces with the least value. Say which pieces would work better as standalone components.

E. **GZ Lite.** What role should GZ Lite play? Does it already show signs of the accretion that slowed gzkit? Give evidence from the gzlite repository.

F. **The light/heavy line.** What concrete conditions should decide whether a project needs heavier governance than GZ Lite gives?

G. **What would prove you wrong.** Name the evidence that, if the owner found it, should change your recommendation.

Cite a file path for each factual claim about the repositories. Keep the evaluation under 2,000 words.
