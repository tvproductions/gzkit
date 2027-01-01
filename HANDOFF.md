# Handoff, 2027-01-01

For the agent that resumes, on any machine. Read this, then [where we are](docs/governance/specifications/where-we-are.md) and the [waiting list](docs/governance/specifications/waiting-list.md). Compare this file with its last version in Git, and name anything dropped. This is the first one, so the last handoff was `.gzkit/handoffs/20270101T153743Z-taxonomy-specification-published-in-draft.md`.

**Why it stops here.** The operator asked for a handoff and a sync before talking about the integrity levels. The talk is next, in this session or another.

## Strategic: what we are here for

gzkit gives one person control of software built by AI agents. The ADR and OBPI process is being replaced by records the operator can read and decide on. The operator put the specification of those records ahead of everything: *"there is NOTHING more important than finalizing this."*

Today also showed why it matters. 52 of the operator's decisions had never reached the specification. *"broad and useful work that we design together is routinely discarded because it doesn't survive a session."*

## Operational: where we are, and why it matters

- **Groups 1 to 5 are ruled.** No field is waiting for a ruling. The specification has 51 records and 526 fields: 313 built, 213 ruled and not built.
- **43 of the 52 lost decisions are back in.** Nine wait to be talked about.
- **Group 6 is on hold** until the integrity levels are ruled, because they decide how hard each order is checked.
- **Nothing ruled today is built.** The code still runs the old way.
- **gzkit.org is gzkit's own site now.** The manual is on Read the Docs. The operator lets the agent publish there whenever there is something to read. Rulings are still given in the session.

**Why it matters for what comes next:** the specification goes into force once the levels and group 6 are ruled. Building waits for that.

## Tactical: the next moves, in order, and why

1. **Walk the operator through the integrity levels,** and how their scale of 2026-09-22 lines up with IEEE 1012. They asked for exactly that: *"just walk me through it"*. One step at a time, in plain words. The page is https://gzkit.org/rulings/integrity-levels/. What to bring is under the next heading.
2. **Then the three questions that open again with it:** grades on problems, scores on risks, and checks during the work. One at a time.
3. **Then group 6,** whose page already holds 13 additions from IEEE 1012 and 730: https://gzkit.org/rulings/group-6-words-and-limits/. Check it against the 43 decisions put back today first, since some now overlap.
4. **Then the other eight on the waiting list** that need talking about. The five gates come first: the operator asked for that talk on 2026-09-22.
5. **Put the specification in force,** and bring an ordered list of what to build.
6. **RO-0008,** when the operator sends it back to work in their own words.

## What to bring to the talk about levels

**What the operator ruled:**

- 2026-09-22: two questions for each part of gzkit. Would a failure be noticed? Could it be undone? Added together, they give four bands. Sixteen parts were scored, and the operator changed three scores (`docs/governance/ieee/consequence-bands.md`).
- The same day: no level lets work skip the operator. That was rejected, and the record says not to propose it again.
- 2026-10-07: it is called *integrity level*, and stands beside the lane, which keeps its own meaning.
- 2027-01-01, *"A"*: it comes into the specification and sets how strictly each order is checked.

**What IEEE 1012-2024 says** (clause 5, Annex B, Table 2c):

- Four levels, set by how bad a failure would be and how likely it is. Another scale may be used if it is matched to the four.
- Each level has a least set of checks. Level 3 is the big step: hazards, risks and security are looked at in each stage. At level 4 the independent reviewer runs the joined-up tests.
- A part that can make a critical part go wrong is raised to its level. A level is not lowered without the owner.

**Where the two differ, and nobody has settled it:**

- 1012 asks how bad and how likely. The operator's scale asks how hidden and how lasting.
- By 1012's rule, hooks, gate logic and validators might rise from 3 to 4.
- The matching of bands to levels is the agent's.
- Three of the September scores have no finding behind them, and the file still calls itself provisional.

## What needs the operator

- The nine on the waiting list, and its loose ends.
- Whether `gzkit-web` may have a copy on GitHub, private or public.
- Their own words for RO-0008.
- Whether `tuxedo.local` or another machine still holds the missing recorded outputs.

## How to work with the operator

- **Search their rulings and the older design pages before proposing anything.** Most of today's trouble came from not doing it.
- **Never ask again what is already ruled.** Put it right, and say so.
- **Do not drop a field because it looks tidy.** Use decides.
- **Do not lecture about licenses or AI.** *"This new nanny mode is too much."* gzkit is not an AI system, and IEEE 1012 and 730 may be used.
- **Say what is the operator's and what is the agent's.** The agent once called the operator's own scale "invented".
- One question at a time, on a web page when there is much to see, in plain words.
- airlineops-next must not learn that advice comes from here. gzlite is looking after itself. Work only in this project.

## What is doubtful

- **That the 52 are all.** Five agents read a great deal, and each lists what it did not read (`docs/rnd/lost-decisions-2027-01-01/`). Their unsure items are not on the waiting list.
- **The 43 were placed by one agent** and checked at the source unevenly: the doctrine, the charter, checks, the coordinator, rework and file ownership closely, the rest from the readers' reports. No independent reader has checked them.
- **The `check.py` script** needs the standards as text, in `/private/tmp/claude-501/s/667929629402/scratchpad/read`, which may be cleared. The PDFs are in the operator's iCloud folder `IEEE`.
- **Browsers that saw the old gzkit.org** may hop once through its old address. Clearing the site's data cures it.

## Where things are

- The specification: `docs/governance/specifications/`. Its source is `artifacts/taxonomy-2027-01-01/generator`, on this Mac only, with a safety copy in `source-copy` beside it. Edit the source, and not the pages, except `waiting-list.md`.
- The site: `~/Documents/Code/web/gzkit-web`. Ruling pages are JSON in `content/`. `uv run gzkit-web publish` puts them on gzkit.org. A change to the web server's settings needs the operator's password.
- Projects moved today into `frameworks`, `web`, `va` and `agents` under `~/Documents/Code`. gzkit did not move. Small path fixes in `airlineops-next`, `caprock-connect` and `gz-atlas` are not committed there.
- Not this session's, and left alone in the working tree: RO-0008's changes in `src`, `tests`, the `gz-wp` skill and the manpages, and `docs/governance/record-contents.md`. Commit by path. Sync with `uv run gz git-sync --apply --no-auto-add`.

## What became of the last handoff

**Its next steps**

1. An independent reader for the newest parts: **done.** 15 findings, all settled.
2. Put the proposals to the operator: **done** for groups 1 to 5. Of the four it named, two are ruled (a proof lasts until its requirement changes; a broken promise is a repair and a new one is new work), and IEEE 730 and 1012 may be used. The new kinds of id are in group 6, still open.
3. Ask for the decision on RO-0008: **not done.** Still open, above.
4. Commit RO-0008's fixes once it is back at work: **not done.** It waits on 3.
5. Build steps 4 to 7 of the contract: **not started.** It waits for the specification.

**Its open items**

- Emergencies, risks and risk types not built: **still open,** among the 213 fields.
- Amend the requirements model: **partly done.** The rest is on the waiting list.
- `record-contents.md`: **still open,** on the waiting list.
- A home for the generator: **half done.** A safety copy is in Git. On the waiting list.
- Licensing of IEEE 730 and 1012: **settled.**
- Files outside RP-0005's footprint committed under its trailer: **not touched,** still open.
- The old labels, contract line 3025: **not touched,** still open.
- Step 3's four commands, on the contract: **not touched,** still open.
- Contract decisions 4 to 8: **not touched,** still open.
- Landed closes need Git 2.31 or newer: **not touched,** still open.

**The two automatic bookmarks of 2027-01-01** (15:44 and 16:46) held nothing beyond the time each session ended.

**Dropped:** nothing.
