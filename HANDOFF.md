# Handoff, 2027-01-01, second of the day

For the agent that resumes, on any machine. Read this, then [where we are](docs/governance/specifications/where-we-are.md) and the [waiting list](docs/governance/specifications/waiting-list.md). The last handoff is this file at commit `c203ea927`. Compare the two, and name anything dropped.

**Why it stops here.** The operator asked for a handoff and a sync at a reasonable breaking point. The four integrity levels are ruled, and a page is waiting for their answer.

## Strategic: what we are here for

gzkit gives one person control of software built by AI agents. Its records are being specified so that the operator can read them and decide on them, and the operator puts that ahead of everything: *"there is NOTHING more important than finalizing this."* What we design together has to outlast the session it was made in.

## Operational: where we are, and why it matters

- **Groups 1 to 5 are ruled.** The specification has 51 records and 527 fields: 313 built, 214 ruled and not built.
- **The integrity levels are ruled:** negligible, marginal, critical and catastrophic, one list of four on IEEE 1012's own names. They are in [how hard to check](docs/governance/specifications/standing-rules.md#how-hard-to-check).
- **Where each part of gzkit belongs is proposed,** and waits for the operator.
- **43 of 52 lost decisions are back in.** Nine wait to be talked about.
- **Group 6 is on hold** until the levels are finished.
- **Nothing ruled today is built.** The code runs the old way.

**Why it matters for what comes next:** the levels decide how each order is checked, so group 6 cannot be finished without them, and the specification cannot go into force without group 6.

## Tactical: the next moves, in order, and why

1. **Get the operator's answer on where each part belongs:** https://gzkit.org/rulings/integrity-levels-placed/. Then write it into the specification, as data that `gz` can read later.
2. **Ask whether work that keeps going wrong is raised a level.** The agent proposed it twice and the operator did not answer.
3. **Then the three questions that are open again,** one at a time. Each may now have a simple answer, since the four words exist:
   - Does a GitHub issue say how bad it is, in the same four words?
   - Does a risk?
   - Which checks are made during the work, at critical and above? IEEE 1012 asks at each stage what could go wrong.
4. **Then group 6:** https://gzkit.org/rulings/group-6-words-and-limits/. First check it against the 43 decisions put back and the levels, since some rows now overlap. Take its "On hold" line off.
5. **Then the other eight to talk about,** on the waiting list. The five gates come first: the operator asked for that talk on 2026-09-22.
6. **Put the specification in force,** and bring an ordered list of what to build.
7. **RO-0008,** when the operator sends it back to work in their own words.

## What the operator ruled since the last handoff

- IEEE 1012 is the base, for its rigor, *"because of the model stochasticity"*.
- *"There's 4 things there, so let's make them 4 things."* One word for each level, with no second list.
- Their examples: personal information shared is catastrophic, and rare. A destroyed repository or database is critical: *"I've definitely experienced the agent destroy the repo and or database."* Most faults are marginal, and *"the hugest cause of misalignment"*. Negligible is the outcome of having appraised something.
- *"yes, false record is critical, deciding in my name is catastrophic"*

**What the agent recommends, and the operator has not ruled on:** the placing of each part; that an unplaced part counts as critical until it is appraised; and raising the level of work that keeps going wrong.

## What needs the operator

- The placing of the parts, above.
- The nine on the waiting list, and its loose ends.
- Whether `gzkit-web` may have a copy on GitHub, private or public.
- Their own words for RO-0008.
- Whether `tuxedo.local` or another machine still holds the missing recorded outputs.

## How to work with the operator

- **Search their rulings and the older design pages before proposing anything.** Most of the day's trouble came from not doing it.
- **Never ask again what is already ruled.** Put it right, and say so.
- **Go to the standard itself before saying what it asks.** The agent first put independent tests at level 4. They begin at level 3.
- **Keep it simple.** The operator turned down a two-list scheme for four plain words, and was right to.
- **Do not drop a field because it looks tidy.** Use decides.
- **Do not lecture about licenses or AI.** gzkit is not an AI system, and IEEE 1012 and 730 may be used.
- **Say what is the operator's and what is the agent's.** The agent once called the operator's own scale "invented".
- One question at a time, on a web page when there is much to see, in plain words.
- airlineops-next must not learn that advice comes from here. gzlite is looking after itself. Work only in this project.

## What is doubtful

- **That the 52 are all.** Five agents read a great deal, and each lists what it did not read (`docs/rnd/lost-decisions-2027-01-01/`). Their unsure items are not on the waiting list.
- **The 43 were placed by one agent,** and checked at the source unevenly: the doctrine, the charter, checks, the coordinator, rework and file ownership closely, and the rest from the readers' reports. No independent reader has checked them.
- **What each level asks for** was read from Tables 1c and 2c of IEEE 1012 by one agent, mostly in the parts on requirements, design and building. The parts on moving into use and upkeep were read only in the table.
- **The `check.py` script** needs the standards as text, in `/private/tmp/claude-501/s/667929629402/scratchpad/read`, which may be cleared. The PDFs are in the operator's iCloud folder `IEEE`.
- **The operator's browser** still hopped once through the old gzkit.org address when last asked. Clearing the site's data cures it. They have not said whether they did.

## Where things are

- The specification: `docs/governance/specifications/`. Its source is `artifacts/taxonomy-2027-01-01/generator`, on this Mac only, with a safety copy in `source-copy` beside it, which is refreshed by hand. Edit the source, and not the pages, except `waiting-list.md`.
- The site: `~/Documents/Code/web/gzkit-web`, on this Mac only. Ruling pages are JSON in `content/`. `uv run gzkit-web publish` puts them on gzkit.org, which the agent may do whenever there is something to read. Rulings are given in the session. A change to the web server's settings needs the operator's password.
- Projects moved today into `frameworks`, `web`, `va` and `agents` under `~/Documents/Code`. gzkit did not move. Small path fixes in `airlineops-next`, `caprock-connect` and `gz-atlas` are not committed there.
- Not this session's, and left alone in the working tree: RO-0008's changes in `src`, `tests`, the `gz-wp` skill and the manpages, and `docs/governance/record-contents.md`. Commit by path. Sync with `uv run gz git-sync --apply --no-auto-add`.

## What became of the last handoff

**Its next moves**

1. Walk the operator through the levels: **done.** The four are ruled.
2. The three questions open again: **still open,** move 3 above.
3. Group 6: **still open,** move 4.
4. The other eight to talk about: **still open,** move 5.
5. Put the specification in force: **still open,** move 6.
6. RO-0008: **still open,** move 7.

**What it brought to the talk about levels**

- The operator's two questions of September: **replaced** by the four words. They still help to say how bad a failure is.
- No level skips the operator, and levels stand beside the lane: **in the specification.**
- Whether guards rise to the level of what they guard: **proposed** on the waiting page.
- The matching of bands to levels, and the three scores with no finding behind them: **settled** by replacing the bands. The file says so.

**What needed the operator:** the nine, the copy of `gzkit-web`, the words for RO-0008 and the missing outputs are **all still open,** and listed above.

**What was doubtful:** all four are **still doubtful,** and written out above.

**Items it carried from before:** the five it marked "not touched" (files outside RP-0005's list, the old labels, step 3's four commands, contract decisions 4 to 8, and Git 2.31) are **now on the waiting list,** with `record-contents.md`, the requirements model and a home for the generator. Emergencies, risks and risk types are **still not built,** among the 214 fields.

**Dropped:** nothing.
