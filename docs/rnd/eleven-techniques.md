# R&D run — eleven-techniques

> Diamond 1 of the double diamond. This record defines the problem and names what is
> warranted; it produces no fan-out artifact and authorizes none. Opened 2026-12-06T09:49Z.

**Challenge.** The operator pasted the transcript of a video, Thom Code, *Programming Skills
Smart Programmers Use That Average Programmers Never Heard Of* (2026-12-02), which walks
through eleven debugging, change, testing, performance and design techniques, and asked,
verbatim:

- *"how can these help gzkit?"* (2026-12-06, session `7f296c4c`)
- *"open the gz-rnd session after the glossary run"* (2026-12-06)
- *"proceed"* — on handoff `20261206T090116Z`, whose step 2 opens this run (2026-12-06)

<!--
HOW TO USE THIS FILE

Append entries as they resolve, in the middle of the conversation. Do not save them up
and write this file at the end — a record composed afterwards is a reconstruction.

Two entry kinds, and only two:
  ## source · <name>     a primary source, cited and quoted verbatim, never summarized
  ## decision · <what>    something settled in session, with the reasoning behind it

Sources come first. A name, a mapping or a claim about a text becomes a decision only after
the text has a source entry that was read. Material from an earlier dialogue is a source.

A decision may carry `commissions:` naming the disposition it warrants. There is no
plan-item kind — work is never commissioned without recorded reasoning.

Two things do NOT become entries here. They resolve outward, carrying this run's slug:
  a term    -> the project glossary; until its home is named, a decision entry here
  an insight -> gz insights remember

Keep the disposition map below current as decisions land, not at the close.
-->

---

## decision · the run is opened, after the DDD-discipline run and before O8

The operator booked this run's place on 2026-12-06, verbatim: *"open the gz-rnd session
after the glossary run"*. The glossary run (`docs/rnd/ddd-discipline.md`) was signed off
the same day. On resuming handoff `20261206T090116Z`, whose step 2 opens this run, the
operator ruled, verbatim: *"proceed"*, booked with `gz handoff decide` (session
`985e6aea`). Step 3 of that handoff, read before opening: CI on `bc8594f22` passed the
windows check, the ubuntu check and coverage-floor; the full-strength report's job failed
as expected, its log listing 576 `hexagon_tests` and 2 `sensitivity-floor-violation`
findings, the 578 the handoff carried. Found in the same reading, and not in the handoff:
the scheduled *Dependency currency* workflow has failed on three consecutive days
(2026-12-04 to 12-06) on `gz-mutation-witness 0.5.0 (latest 0.6.0): behind upstream, no
hold`. It is outside this run's subject; it is reported to the operator separately.

## source · the video's transcript (secondary)

Thom Code, *Programming Skills Smart Programmers Use That Average Programmers Never Heard
Of*, YouTube, 2026-12-02; transcript pasted by the operator 2026-12-06 · read in full
2026-12-06. **Secondary**: it is an account of eleven primary texts and verifies nothing
about them. The full transcript stays out of this public repository as third-party
content; it is held in the operator's session log `7f296c4c`.

> "that's 11. the wolf fence, get bict, delta debugging, the pickaxe, Chesterton's fence,
> characterization tests, the mcato method, property based testing, flame graphs, latency
> numbers, and parse don't validate. And if you noticed, almost none of these are about
> writing code faster. They're about being less wrong, shrinking the search, understanding
> before changing, measuring instead of guessing."

The eleven, with the primary source the video names for each, every one unread by this run
so far:

| # | Technique, as the video names it | Primary source it names |
|---|---|---|
| 1 | the wolf fence algorithm | E. J. Gauss, *Communications of the ACM*, 1982 |
| 2 | git bisect, and git bisect run | the git documentation |
| 3 | delta debugging | Andreas Zeller and Ralf Hildebrandt (the Mozilla case study) |
| 4 | git's pickaxe, `git log -S` | the git documentation |
| 5 | Chesterton's fence | G. K. Chesterton, *The Thing*, 1929 |
| 6 | characterization tests | Michael Feathers, *Working Effectively with Legacy Code*, 2004 |
| 7 | the Mikado method | Ola Ellnestam and Daniel Brolund, *The Mikado Method* |
| 8 | property-based testing | Koen Claessen and John Hughes, QuickCheck, 2000; Hypothesis for Python |
| 9 | flame graphs, and Knuth's 3% | Donald Knuth, 1974; Brendan Gregg, 2011 |
| 10 | latency numbers every programmer should know | Jeff Dean, Stanford talk, 2010, after Peter Norvig |
| 11 | parse, don't validate | Alexis King, 2019 |

Why it bears: it is the material the operator asked about. Its thesis line, *"being less
wrong, shrinking the search, understanding before changing, measuring instead of
guessing"*, reads close to the ANTI-VIBING MANTRA of root `AGENTS.md`; that is a mapping
held as a hypothesis until both sides are read.

## source · the agent's first mapping, given in chat before this run (hypotheses, unread)

Session `7f296c4c`, the agent's reply to *"how can these help gzkit?"*, as handoff
`20261206T090116Z` § Important Context carries it · read 2026-12-06. It was drawn from no
source read and commissions nothing; it enters only as candidates for the frontier:
Chesterton's fence with the pickaxe as a witness that the airlock cites why a guard exists
before it is removed (`src/gzkit/red_witness.py:220` already names ``git log -S``, unread
in full); property-based tests over corpus compose and playback, semantic identifier
ordering, ledger replay and frontmatter round trips, with Hypothesis a third-party
dependency under the STDLIB-FIRST DOCTRINE; `git bisect run` and delta debugging as a
minimal-reproduction step for GHIs; Mikado for the drydock's prerequisite trees;
characterization tests in tension with `AGENTS.md` DO IT RIGHT #6 and the tautological-debt
ceiling.

## source · the debugging texts: wolf fence, git bisect, delta debugging, the pickaxe

`docs/rnd/eleven-techniques/sources/debugging-primary-texts.md` · research report, landed
verbatim 2026-12-06; cited, never summarized here. What it holds, by text:

- Gauss, CACM 25(11) 1982: **not obtained**. Every ACM host refused automated retrieval
  (HTTP 403); the file records each refusal. The text must come from the operator. Nothing
  the video says of it is checked.
- `git bisect` and `git bisect run`: read in part from git-scm.com, quotations checked
  against the installed manual page (git 2.54.0).
- Zeller and Hildebrandt, IEEE TSE 28(2) 2002: author-hosted copy, read in part;
  Definition 10 and Figure 5 transcribed from page images. Not compared with the IEEE
  version, whose page returned empty.
- `git log -S`, `-G`, `--pickaxe-regex`, `--pickaxe-all`: read in part, those entries.

The report's § *What the video says that the source does not* departs from the video
twice: the 896-line page fell to one line in 57 test runs, not 139 (139 is the whole Mozilla
study); and `-S` finds only commits that change the **number of occurrences** of a string,
so it misses a commit that moves one, which the video's *"every commit where that text was
added or removed"* does not say. The two departures confirm the secondary source is not to
be relied on for any detail.

## source · the performance and design texts: Knuth, flame graphs, latency numbers, King

`docs/rnd/eleven-techniques/sources/performance-and-design-primary-texts.md` · research
report, landed verbatim 2026-12-06; cited, never summarized here. What it holds, by text:

- Knuth, ACM Computing Surveys 6(4) 1974, p. 268: **not obtained** (ACM, HTTP 403, both
  article and PDF; no author-hosted copy). The text must come from the operator. The
  *"97%"* and *"critical 3%"* wording the video gives is unchecked.
- Gregg on flame graphs: read in part, his own flamegraphs page and his USENIX ATC 2017
  slides. *The Flame Graph* in ACM Queue and CACM 2016: **not obtained** (HTTP 403); it is
  the text that carries the origin story. The Python 3.14 and 3.15 docs on `cProfile`,
  `-X perf` and the 3.15 sampling profiler: read in part.
- Dean's LADIS 2009 deck (table on slide 24) and Stanford CS295 deck (slide 13), Norvig's
  *Teach Yourself Programming in Ten Years*: read in part. Dean's Stanford 2010 deck:
  retrieved, read only in part, no table found.
- King, *Parse, don't validate*, 2019: fetched whole, the definitional and practice
  passages quoted.

The report departs from the video on four points: the *"40% more CPU"* figure is in no
Gregg page read; 2011 is the release Gregg dates, not an invention date; width is how often
a frame was sampled and Gregg says the x-axis is not time; the table appears in Dean's 2009
deck before the 2010 talk, and no Dean slide read credits Norvig. King's own qualifier,
*"as far as possible, but no further"*, and her word for what validation does, *"throws it
away"*, are what the video drops.

## source · the change and testing texts: Chesterton, Feathers, Mikado, QuickCheck

`docs/rnd/eleven-techniques/sources/change-and-testing-primary-texts.md` · research
report, landed verbatim 2026-12-06; cited, never summarized here. What it holds, by text:

- Chesterton, *The Thing*: the fence passage quoted whole, checked against page images of
  the 1930 Dodd, Mead edition (archive.org); the 1929 first edition not seen (HathiTrust,
  HTTP 403).
- Feathers: the book's preface from the publisher's sample, his 2002 Object Mentor paper
  in full (Wayback capture) and his 2016 post *Characterization Testing* in full. The
  book's chapter 13 definition: **not obtained** (O'Reilly, HTTP 403); it must come from the
  operator.
- Ellnestam and Brolund: the authors' site, their 2009 post and their 2013 *Methods &
  Tools* article (a Manning-permitted chapter 1 excerpt). The book's own recipe, § 1.2:
  **not obtained**.
- Claessen and Hughes, ICFP 2000: read in full from a course-archive copy, **not** an
  author or publisher host (the author copy's host is gone; ACM, HTTP 403). Hughes's
  FMCAD 2011 abstract and biography, his 2016 *Experiences* paper in part, Hypothesis's
  README, licence, docs and PyPI entry. PADL 2007: **not obtained**.

The report departs from the video on points that bear on gzkit: the 2000 QuickCheck reports
the first counterexample and has no shrinking of its own; Feathers's wording is
conditional, a characterization test stands *"if you haven't determined that the behavior
you've uncovered is a bug"*, not *"even if wrong"*; Chesterton allows removal once the
fence's use is known, and names three findings that justify it; Hypothesis is MPL-2.0.

## source · gzkit's side of the debugging techniques: the defect's life, read in full

Read in full 2026-12-06: `.gzkit/skills/ghi-author/SKILL.md` (v1.12.1) and
`.gzkit/skills/ghi-close/SKILL.md` (v2.15.1); root `AGENTS.md` § Defect-fix routing.
Read in part: `src/gzkit/dispatch_stamp.py` (`_git_runs`, `names_gz`) and
`src/gzkit/git_spawn_boundary.py` (`isolated_git_env`).

What the skills ask for, verbatim. `ghi-author` step 2, the minimum evidence for a defect:

> "Where the defect came from, when it can be established: the commit, GHI or ADR that
> introduced it. Write `unknown` rather than guess, and `multiple` with each id when
> several did."

`ghi-close`, the closure contract and its reopen rule:

> "Boundary | Relevant inputs, states, producers and consumers; explain the failure
> mechanism connecting them"

> "A reproduction is preferred, but an identified untested required state or
> contradictory data flow is sufficient to require a focused check."

> "repeated reopening is a trigger to change method, never permission to waive an
> unresolved defect or cap the number of necessary repairs."

Neither skill names an instrument for establishing the origin, localizing the mechanism or
shrinking the reproduction. `git bisect run` appears in gzkit only as a spawn form the
guards read: `_git_runs` reads what a `bisect run` command executes, so a `gz` call under
it is stamped (RP-12 rulings 34 and 41), and `isolated_git_env` scrubs the variables a
`bisect run` would leak into fixture git.

**Measured 2026-12-06.** `gh issue list --state all --search '"Introduced by" in:body'`
returned 272 issues carrying the origin line. Classified by the line's first word: 88 say
`unknown`, 73 say `multiple`, 111 name something else (an id, a commit, or prose such as
*"no defect yet"*; that bucket is not hand-checked). The 88 run from 2026-10-04 to
2026-12-04. Nearly a third of the issues that carry the line leave the origin unknown.

## decision · Q1 — the techniques help both: the agents' own practice and gzkit as a product

Put open, 2026-12-06: *when you ask "how can these help gzkit?", whose practice should
change?* The agent's reading was put beside it: A, the agents doing gzkit's own work
(habits in skills and rules; cheap, advisory and unwitnessed); B, gzkit as a product
(capabilities shipped to adopters; stronger, and each one a build); C, both, sorted
technique by technique (recommended, because some of the eleven are habits and others land
on surfaces gzkit already governs: guard removal, the proof channel of a REQ, DO IT RIGHT
#6, Pydantic at the boundary). The operator, verbatim: *"both"*.

So each technique the run carries is placed on one side, the other, or both, and each
placement is a mapping that reads gzkit's side in full before it is put.

## decision · Q2 — the search techniques sit at fix time, in ghi-close

Put open, 2026-12-06: *where in a defect's life should the search techniques
(`git bisect run`, delta debugging, the pickaxe) sit?* Both sides were read in full first:
the debugging texts (source entry above; Gauss unread, so the wolf fence is not part of the
mapping) and `ghi-author` and `ghi-close` (source entry above). The agent's reading beside
it: A, at filing, `ghi-author` step 2, before writing `unknown` (attacks the measured 88 of
272, costs filing time); B, at fix time, `ghi-close` Phase 1, localize and shrink before
fixing, the minimal reproduction entering the closure contract's acceptance evidence
(gives *"change method"* a named method; the issues already filed keep `unknown`); C, both,
named once and pointed at by both skills (recommended). The operator, verbatim: *"b"*.

The operator did not take the recommendation. Filing stays as it is: `ghi-author` step 2
keeps asking for the origin and keeps allowing `unknown`. The search lives where the defect
is worked.

**commissions:** 4 — draft a `ghi-close` Phase 1 step that localizes (`git bisect run`
against the failing check, the pickaxe on the suspect string, `-S` read as a change in the
number of occurrences) and shrinks (delta debugging's habit) before the fix, the minimal
reproduction carried into the contract's Acceptance; on the operator's go on row 4.

## source · gzkit already runs a check against a past tree: the RED witness

`src/gzkit/red_witness.py` · read in full 2026-12-06 (841 lines). It is what `gz arb red`
runs (`src/gzkit/commands/arb.py`, `_arb_red_commit`, located, not read). Four things in
it bear on a bisect instrument:

- **It already uses the pickaxe.** `resolve_introducing_base` runs
  ``git log -S '@covers("<req_id>")' --reverse`` to find the commit a covering test entered,
  and takes its parent as the base: *"a wrong base is worse than no base"*.
- **It runs a test on a past tree in a throwaway worktree** (`base_tree_worktree`,
  `git worktree add --detach`, removed with `--force`), never on the live checkout.
- **It bounds nesting.** `witnessing` and `refuse_nested_witness` refuse a witness of a
  repository a witness above already witnesses, after *"the 2026-12-02 runaway"* (GHI
  #1422). A `bisect run` whose script runs `gz` or the tests is a witness of past trees and
  meets the same bound.
- **It refuses to read drift as a verdict.** On a reconstructed (old) base, an
  ImportError *"is as likely to be unrelated drift as the implementation under test, and it
  witnesses nothing either way"*; such a run is `not-applicable`, never a finding. git's own
  contract has the same slot: from the git documentation (debugging source above), *"The
  special exit code 125 should be used when the current source code cannot be tested"*,
  and the revision is skipped.

## decision · Q3 — the fix-time search leaves no receipt yet; decide after use

Put open, 2026-12-06: *should the fix-time search leave a receipt: a `gz` verb that runs
`git bisect run` against a failing check and books the commit that introduced the defect,
for the close comment to cite as it cites `gz arb red`?* Both sides read first: the git
documentation (debugging source) and `red_witness.py` (source above). The agent's reading
beside it: A, no verb, the agent pastes the output (free, unwitnessed); B, a
receipt-producing verb proposed now under row 1 and built after return to service, most of
it already in `red_witness.py` (recommended); C, land A's step, and build the verb only if
real fixes show the plain step skipped or its pasted output untrustworthy. The operator,
verbatim: *"c"*.

So the Q2 step lands as text, and the verb waits on evidence from its use. No verb is
proposed under row 1 by this run.

**commissions:** 6 — the bisect verb is not pursued now. Revisit when the Q2 step in
`ghi-close` has been used on real fixes and its close comments show the search skipped, or
its pasted output disagreeing with what a re-run finds. The evidence lives in the close
comments of GHIs fixed after the step lands.

## source · gzkit's side of Chesterton's fence: how gzkit removes things

Read 2026-12-06. In full: `.gzkit/skills/gz-airlock/SKILL.md` (v1.3.1),
`.gzkit/skills/gz-context-diet/SKILL.md` (v1.1.7), `docs/user/manpages/content.md` § retire,
`.gzkit/rules/skill-surface-sync.md` § Retirement policy. In part:
`.gzkit/chores/instructions-files-diet/CHORE.md` (§ Policy and Guardrails, § 4, § When to
stop and ask). Not read: how a validator, a guard, a test or a baseline entry is removed;
the advisory scorecard rows the diet gates on.

What each removal asks of the remover, verbatim:

- `gz content retire`: *"`--reason` is required on **every** tier. It becomes the
  retraction row's text"*; *"**Nothing is deleted.**"*; a retirement that moves
  invariant-tier liveness *"requires a named `--attestor`"*.
- Rule retirement: *"Its doctrine moves first, to a named home … Retiring never deletes
  doctrine."*
- The diet: *"bullet retention is gated on the advisory scorecard … not author
  judgment"*; *"A trim that removes a witnessed rule is an invariant relaxation wearing a
  diet's clothes"*; and § 4, *"Nothing has been written yet and nothing may be until the
  operator rules on the specific items."*
- The airlock: no removal language. It reads a target's seam map on the way in and the
  drift on the way out, and *"is not a verification gate"*.

What none of them asks: the reason the thing was put there. `--reason` records why it goes,
not what it was for; the scorecard decides whether a bullet is witnessed, not why it was
written; the retirement policy keeps doctrine's meaning, not its origin. Chesterton's test
is the other question, *"If he knows how it arose, and what purposes it was supposed to
serve"*, and his three licences to remove (the purposes *"were bad"*, *"have since become
bad"*, *"are no longer served"*) are answers to it.

## decision · Q4 — a removal says what the thing was for: in the verbs, and as practice where no verb exists

Put open, 2026-12-06: *when an agent removes something in gzkit (a canon entry, a rule, a
guard, a test, code), should it first have to say what that thing was for?* Both sides read
first: Chesterton's passage whole (change-and-testing source) and gzkit's removal surfaces
(source above, with what was not read named). The agent's reading beside it: A, agent
practice, one rule line, pickaxe then state origin and purpose (cheap, unwitnessed); B, the
removal verbs that already take `--reason` also take the origin and one of Chesterton's
three licences as a closed set, checked by the verb, with A's practice line where no verb
exists (recommended; new capability, proposal only; a closed set's member needs a recorded
ruling anyway); C, not pursued, gzkit's removals already pass the operator or a witness.
The operator, verbatim: *"b"*.

The term the run uses is Chesterton's own, **fence**, and his three findings are the
licences: *bad*, *became bad*, *no longer served*. A term held here until the project
glossary exists (`docs/rnd/ddd-discipline.md`, RP-12 ruling 301).

**commissions:** 1 — propose: a removal verb that takes a reason also takes the removed
thing's origin and one licence from the closed set of three; `gz content retire` is the
instance read. Which other verbs it reaches waits on reading how a guard, test, validator
or baseline entry is removed, which this run has not done.
**commissions:** 4 — draft: one practice line for a removal no verb carries (code, tests),
run the pickaxe and state the origin and the licence before removing.

## source · gzkit's side of characterization tests: the test policy

`.gzkit/rules/tests.md` (rule version 0.29.3) · read in full 2026-12-06; root `AGENTS.md`
§ DO IT RIGHT #6, read in full. Not read: the tautological-debt ceiling and its scanner;
`docs/governance/hexagonal-architecture.md` § Testing; `docs/governance/tests-rationale.md`.

The policy derives every test from a requirement, verbatim:

> "**Derivation rule:** test cases derive from the brief's acceptance criteria, not from the
> implementation"

> "**Tests assert semantics, not strings (invariant 6f).** Assertions derive from the REQ
> or skill contract, not from a run of the code."

> "**Red:** … A test that passes on first run is not Red."

> "**Every hexagon test names its REQ** with `@covers`; a test proving no requirement has
> no place in the hexagon."

`AGENTS.md` § DO IT RIGHT #6: *"Tests assert semantics derived from the REQ, not strings
from a run of the code; a test that cannot fail when the logic changes is wrong."*

Feathers's characterization test is the inverse on each point, by his own account
(change-and-testing source): *"correct behavior is defined by what the set of classes did
yesterday, not by any external standard of correctness"*; it passes on its first run by
construction; and its purpose is an invariant held while refactoring, *"build the invariant
first, then refactor"*, to be tightened later, *"We can revisit our tests periodically to
tighten up their conditions"*. It is a different kind of test with a different purpose,
not a weaker REQ test. The case it was made for, a large refactor of code whose behavior
no REQ states, is one gzkit faces in moving its code into the hexagon (the hexagonal
rule's § Verify: *"gzkit's code has not migrated"*). How much of that code no REQ covers
is not measured here.

## decision · Q5 — no characterization tests: a refactor of uncovered code admits its REQs first

Put open, 2026-12-06: *is there a place in gzkit for tests that pin what the code does
today, rather than what a REQ says?* Both sides read first: Feathers in his own words
(change-and-testing source) and the test policy in full (source above). The agent's reading
beside it: A, no, DO IT RIGHT #6 stands and the code's REQs are admitted before it is
refactored; B, yes, a declared carve-out like the output-form fixtures, never a REQ's proof,
promoted or deleted when its refactor lands (recommended); C, yes, a throwaway harness run
before and after, never committed. The operator, verbatim: *"a"*.

The test policy stands as written. Feathers's *"invariant first"* is met in gzkit by the
requirement, not by yesterday's output.

**commissions:** 6 — characterization tests are not pursued: gzkit derives every test
from a REQ (`AGENTS.md` § DO IT RIGHT #6, `.gzkit/rules/tests.md` § Red-Green-Refactor),
and the operator ruled the derivation stands. Revisit only on an operator ruling that
changes DO IT RIGHT #6.

## source · gzkit's side of the Mikado method: how an order gets its tasks

Read 2026-12-06. In full: `docs/rnd/repair-work-organization.md` (the record that ruled
the four levels). In part: `docs/governance/harbor-ro12-contractor-kit.md` ruling 46 and
the lines naming the freeze; `src/gzkit/models/catalog.py` (module docstring, `Outcome`).
Root `AGENTS.md` § Operator Doctrine, the local-worktree ruling. Not read: the order
ledger (`order_ledger.py`) and the rest of the contractor kit.

The order is where tasks are married to REQs, in what order, and it freezes
(`repair-work-organization.md`, the level table): *"Which REQs marry which tasks, in what
order; the freeze; inspection and buy-back"*, decided by *"Coordinator and inspector"*.
Exploratory repair is answered by the freeze: *"a repair package stays open while each
repair order freezes once its REQ is known."*

What the order record holds, ruling 46, verbatim: *"the order's id, its package, its
aliases, its purpose and its procedure in prose … and no REQ list"*; *"the tasks' order is
the ledger's, since TASK ids are minted at run time and never pre-registered"*. Option C
of that ruling, *"an ordered planned task list, pre-registering TASK ids"*, was put and
not taken.

Where an experiment may run: *"a subagent may work in an ephemeral local git worktree that
is never pushed; its result lands on main through the single writer"* (operator,
2026-09-27, verbatim *"local worktrees are fine"*). `red_witness.py` already builds such a
tree (source above).

The Mikado method, in its authors' words (change-and-testing source): *"Set a goal,
Experiments, Visualization, and Undo"*; a naive attempt, its breakages written down as
prerequisites, then *"Revert the code to the previous working version"*; *"the map is the
only artifact"*; the work done *"from the leaves and in the opposite direction of the
dependency arrows"*. It is a way of finding an order's task list and its sequence before
the work is committed, which is the step gzkit's order performs before its freeze and
which no gzkit text says how to do.

## decision · Q6 — an order finds its tasks the Mikado way, as the coordinator's practice

Put open, 2026-12-06: *should an order find its tasks and their sequence the Mikado way
before it freezes?* Both sides read first (sources above). The agent's reading beside it:
A, the coordinator's practice, a naive attempt in a throwaway worktree, the breakages
written into the order's prose procedure as prerequisites, undo, then leaves-first; it
fits ruling 46 as it stands (recommended); B, the graph as data on the order record,
colliding with ruling 46 and the task-discovery rule; C, not pursued. The operator,
verbatim: *"A"*.

The run uses the authors' terms: the **Mikado graph** (*"the map"*), a **prerequisite**,
**undo**. Held here until the project glossary exists.

**commissions:** 4 — draft the Mikado step into the coordinator's procedure: before an
order freezes, a naive attempt in an ephemeral local worktree, its breakages written into
the order's prose procedure as prerequisites, the attempt undone, the tasks run from the
leaves. Its home is the `gz-repair-pipeline` skill, which RP-12 O8 builds and which does not
exist yet, so the draft lands with O8 or after it, on the operator's go on row 4.

## source · gzkit's side of property-based testing: the dependency posture

Read 2026-12-06. In full: root `AGENTS.md` § STDLIB-FIRST DOCTRINE; `.gzkit/rules/tests.md`
(source above); `pyproject.toml` `dependencies` and `[dependency-groups] dev`. Not read:
Hypothesis's documentation on settings, seeds or its example database, so nothing here
says how deterministic it is; which gzkit modules have a property worth stating.

- STDLIB-FIRST binds runtime dependencies: *"A runtime dependency, new or existing, needs
  ADR or OBPI rationale naming the capability stdlib cannot supply"*, and *"`unittest`
  (pytest is blocked by the `forbid-pytest` hook)"*.
- A dev dependency has a precedent, ruled one at a time: `pre-commit` entered the dev
  group on an operator ruling, its comment reading *"A dev tool, not a runtime dependency,
  so gzkit's wheel still carries none (STDLIB-FIRST is unaffected)"* (GHI #1330, operator
  2026-11-19, *"Dev dependency"*).
- `tests.md`: *"Table-driven tests with deterministic seeds"*; a unit test is *"fast,
  isolated, deterministic"*, *"< 200ms"* in the two-runners table.

The texts (change-and-testing source): the 2000 QuickCheck states a property and reports
the first counterexample, *"Falsifiable, after 1 tests"*, with no shrinking of its own; it
grows the size bound so a small counterexample is *"more likely"*. Shrinking is Hughes's
later account and Hypothesis's, which *"reports the simplest possible one"*; Hypothesis is
MPL-2.0.

## decision · Q7 — properties over seeded generated inputs, stdlib only

Put open, 2026-12-06: *should gzkit's tests state properties that must hold for generated
inputs, and if so, with what?* Both sides read first (sources above). The agent's reading
beside it: A, Hypothesis as a dev dependency on the `pre-commit` precedent, its fit with
deterministic seeds unread; B, stdlib only, a property checked over inputs from
`random.Random(seed)` in a table-driven test, the 2000 QuickCheck form, no shrinking, a
counterexample shrunk by hand with Q2's habit (recommended); C, not pursued. The operator,
verbatim: *"B"*.

A property is still derived from a REQ: the derivation rule of `tests.md` and Q5's ruling
both stand. The run takes QuickCheck's own word, **property**, and *counterexample* for
what a failing run reports.

**commissions:** 4 — draft into `.gzkit/rules/tests.md` the property form: a REQ-derived
property checked over inputs from a seeded `random.Random`, table-driven, the seed and the
counterexample in the failure message, within the unit tier's time contract.
**commissions:** 6 — Hypothesis is not pursued. Revisit if counterexamples from the stdlib
form prove too large to read without shrinking.

## source · gzkit's side of parse, don't validate: the hexagonal specification

`docs/governance/hexagonal-architecture.md` · read 2026-12-06 from the top through
§ Testing (lines 1 to 212); § Building and migrating, § Domain-driven design, § Present
state and the legacy sections not read. Verbatim:

> "**E2:** an object is created only through a factory that validates, so an invalid
> object never exists"

> "**A value object** is a frozen Pydantic model, created through
> `create(...) -> Self | ValidationErrors`."

> "**Commands and queries carry primitives** and validate them in their own `create`. The
> handler builds the value objects, whose factories check again. Raw strings with rules
> never enter the domain."

> "**Rebuilding from storage never validates.** Only the repository adapter may rebuild a
> stored object"

King (performance-and-design source): *"a parser is just a function that consumes
less-structured input and produces more-structured output"*; *"Use a data structure that
makes illegal states unrepresentable"*; *"Ideally, this should happen at the boundary of
your system, before *any* of the data is acted upon"*; *"Push the burden of proof upward as
far as possible, but no further."*

## decision · parse, don't validate is already canon; nothing is put

Not put to the operator: canon already rules it (`AGENTS.md` § OPERATOR ECONOMY OF
EFFORT, *"Consult canon before asking. Where canon already rules, act and name the
rule"*). The hexagonal specification, from the R&D run signed off 2026-11-11, holds King's
principle in its own terms: E2's factory, the value object's `create` returning `Self` or
errors, raw strings stopped at the boundary, and stored objects rebuilt without
re-validation, which is King's *"stratifying the program into two phases"*. Its handler
building value objects from a command's checked primitives, *"whose factories check
again"*, is a second parse into a richer type, not a repeated check, and so does not
cross King's *"but no further"*. The specification says gzkit's code does not yet conform
and that its § Present state tracks the gaps, so the gap has a home already.

**commissions:** 6 — no action: canon holds the principle (`docs/governance/hexagonal-architecture.md`
§ The principles E2, § Values, entities and storage), and conformance is the hexagon
migration's, tracked in its § Present state.

## source · gzkit's side of flame graphs and latency numbers: its performance population

Read 2026-12-06, bodies in full: GHI #1334, #1426, #1171. Titles only, from
`gh issue list --search "slow OR wall time OR performance OR timeout in:title"`: #835,
#1143, #1144, #1164, #1191, #1253, #1255, #1271, #1306, #1331. A canon search for
`profil` and `flame` found `scripts/profile_unittest_modules.py`, wired to
`.github/workflows/unit-tier-profile.yml` (`test-consolidation-subtest-sweep` CHORE.md,
line 37, read in part); that chore and the script not read in full. Three members, as
their bodies say:

- **#1334**, closed 2026-11-21: `gz adr status` took about 21 s. Its body carries a
  `cProfile` table and the arithmetic, *"31 calls × ~0.63 s = 19.6 s of the 20.8 s"*: one
  `gh api` round trip per tracked GHI, *"run one after another"*. The consumer it broke
  was every session start's 15 s timeout. Class: *"A per-reference network read in a
  status view whose cost grows linearly with the number of GHIs"*. The fix batched the
  reads into one GraphQL call (the `gz-session-handoff` skill's § Trust Model cites it).
- **#1426**, open: a green CI run takes 18 to 21 minutes, bound by the Windows unit tier;
  *"The unit tier is the entire critical path"*. Its last line: *"This family of CI and
  gate duration findings has no tracking locus in the campaign or the advisory-rules
  scorecard; that absence is the operator's to route."*
- **#1171**, closed 2026-10-17: the Windows unit tier ran about 2.3 times Ubuntu's, cause
  unknown when filed; its closure contract asked for *"a per-module duration table for
  both hosts from one commit"*, measurement before a cause.

The texts (performance-and-design source): Knuth is not obtained, so the *"critical 3%"*
is the video's and unchecked; Gregg's flame graph shows where samples fall, its x-axis
*not* time; Dean's 2009 table and Norvig's give the orders of magnitude a napkin estimate
uses. #1334 is the napkin case exactly: a network round trip inside a loop, its cost found
by measurement after it broke a consumer, not estimated before it was built.

## decision · Q8 — speed is worked from a profile and a napkin estimate, and the performance family gets a home

Put open, 2026-12-06: *how should gzkit work on speed?* Both sides read first (sources
above; Knuth not obtained and named so). The agent's reading beside it: A, practice, a
speed fix starts from a stdlib `cProfile` profile cited in the commit, and a design adding
a network or subprocess call per item gets a napkin estimate from the latency table before
it is built; B, A plus a home for the performance family #1426 says has none, a chore
advised under row 3 reading CI job times and the unit-tier profile on a cadence, each
finding leaving as a GHI, the existing profiler chore read first (recommended); C, not
pursued. The operator, verbatim: *"B"*.

The run keeps Gregg's **flame graph** as the picture and does not adopt a renderer: the
stdlib profile is the measurement, and a flame graph's renderer is a third-party tool
that this run read no case for.

**commissions:** 3 — advise a chore that homes the performance family: CI job wall times
and the unit tier's per-module profile read on a cadence, each finding leaving as a GHI,
drafted after reading `test-consolidation-subtest-sweep` and
`scripts/profile_unittest_modules.py` in full, since part of the home may already exist;
the operator directs admission.
**commissions:** 4 — draft the practice: a speed fix starts from a profile cited in its
commit; a design adding a network or subprocess call per item carries a napkin estimate
before it is built. Its homes are named at the draft: the fix path runs through
`ghi-close`, and the design arm's home is unread.

## source · Gauss, *The "Wolf Fence" Algorithm for Debugging*, supplied by the operator

Edward J. Gauss, *The "Wolf Fence" Algorithm for Debugging*, Communications of the ACM
25(11), November 1982, p. 780 (Pracniques) · the PDF the operator supplied 2026-12-06,
asked for after ACM refused automated retrieval (debugging source), held outside the
repository at the operator's path · read in full 2026-12-06. Verbatim:

> "The "Wolf Fence" method of debugging time-sharing programs in higher languages evolved
> from the "Lions in South Africa" method that I have taught since the vacuum-tube machine
> language days. It is a quickly converging iteration that serves to catch run-time
> errors."

> "The same faulty thinking that produced the error in the first place may recur during
> the use of dumps. If one knows where the error is located, a dump can be quite useful.
> The "Wolf Fence" method compels attention to that portion of the program containing the
> error."

> "1. Let A be the territory known to contain the wolf (initially all of Alaska).
> 2. Construct a fence across A, along any convenient natural line that divides A into B
> and C. 3. Listen for the howls; determine if the wolf is in B or C. 4. Go back to Step 1
> until the wolf is contained in a tight little cage."

> "Any convenient PRINT instruction will serve as a "wolf fence." It must display its
> location in order to identify its output uniquely"

> "Convergence can be accelerated by the addition of several fences per iteration.
> The best location for fences is after the label of any program segment."

What it corrects in the video: Gauss's fence goes *"along any convenient natural line"*,
at a program segment's label, several per run if useful; the video's *"one check right in
the middle"* and *"binary search"* are its own. The video's *"Lions in South Africa"* and
vacuum-tube claims are Gauss's own words. His reason for the method is the bias the
anti-vibing mantra names: the reasoning that made the error is not trusted to find it, and
the running program is made to say where it is.

The run now holds two techniques whose names end in *fence*: Chesterton's (Q4, a thing
not removed until its use is known) and Gauss's (a location marker that splits the search).

## decision · Q10 — the wolf fence is the in-code half of the fix-time localization

Put open, 2026-12-06: *should the wolf fence join Q2's `ghi-close` step as its in-code
half of localization?* Both sides read first: Gauss in full (source above) and `ghi-close`
in full (debugging-side source). The agent's reading beside it: A, yes, localization in
history (`git bisect run`, the pickaxe) and in the running code (location-naming prints or
asserts at a segment boundary along a natural line, several per run if useful), then
delta's shrinking, the fences removed before the fix commits, Gauss's reason as the step's
one-line why (recommended); B, no. The operator, verbatim: *"A"*.

**commissions:** 4 — the Q2 step's draft carries the wolf fence: fences placed at segment
boundaries along natural lines, each naming its location, run until the error is caged,
removed before the fix commits; its why in Gauss's words, *"The same faulty thinking that
produced the error in the first place may recur"*.

## source · *fence* in gzkit canon already

Measured 2026-12-06 by a word count over root `AGENTS.md`, `.gzkit/rules/`,
`.gzkit/skills/` and `docs/governance/*.md` (a count, not a read of each use): *fence* 183,
*structural-fence* 86, *fenced* 62, *fences* 34, and fewer others. Read in full above:
`tests.md`, *"Fenced by `tests/commands/test_common_fixtures.py::TestEveryGitSpawnIsInsideTheBoundary`"*,
and its STRUCTURAL-FENCE REQ kind, *"Cross-OBPI invariants scoped to the parent ADR"*. In
gzkit, bare *fence* is a guard that holds a boundary.

## decision · Q11 — the two new fences are always named in full; bare *fence* keeps gzkit's sense

Put open, 2026-12-06: *how should the three senses of fence be named?* The source above and
both texts read first. The agent's reading beside it: A, always qualified, *Chesterton's
fence* and *wolf fence* in full and never bare *fence*, bare *fence* keeping gzkit's sense,
each entry naming bare *fence* as its rejected synonym (recommended); B, rename one, such
as *the provenance question*; C, something else. The operator, verbatim: *"A"*.

This corrects Q4's *"The term the run uses is Chesterton's own, **fence**"*: the term is
**Chesterton's fence**, always in full. Q4's entry stands as written, corrected by this one.

Terms held for the project glossary (RP-12 ruling 301), until its home exists:

| Term | Sense | Source | _Avoid_ |
|---|---|---|---|
| Chesterton's fence | a thing not removed until its use is known; removed under one of three licences, the use *bad*, *became bad*, *no longer served* | Chesterton, *The Thing* | bare *fence* |
| wolf fence | a location-naming marker in running code that splits the search for an error | Gauss 1982 | bare *fence*; *binary search*, which Gauss does not say |
| fence | gzkit's existing sense: a guard that holds a boundary (STRUCTURAL-FENCE, *fenced by*) | gzkit canon | — |
| Mikado graph | the goal and its prerequisites, the map an order's tasks are run from, leaves first | Ellnestam and Brolund | — |
| property | a REQ-derived statement checked over generated inputs | Claessen and Hughes 2000 | — |
| counterexample | the input a property fails on, as reported | Claessen and Hughes 2000 | *minimal*, unless shrunk |

**commissions:** 4 — the six terms go to the project glossary when O8 builds it, each
carrying this run's slug, under the DDD run's standing model.

---

## Disposition map

| # | Disposition | State | What | Reason |
|---|---|---|---|---|
| 1 | catalog, packages, orders and decision records | commissioned | proposed, not initiated: a removal verb that takes a reason also takes the removed thing's origin and one Chesterton's-fence licence from a closed set of three (*bad*, *became bad*, *no longer served*); `gz content retire` is the instance read (Q4) | the operator admits the outcome and initiates the package, or not. Which other verbs it reaches waits on reading how a guard, test, validator or baseline entry is removed. A new closed set's members need a recorded ruling (`models.md`) |
| 2 | GHI / direct fix | not pursued | — | the run found no defect in its subject that a GHI should carry; every finding landed in rows 1, 3, 4 or 6. #1426's missing tracking locus is answered by row 3. The scheduled *Dependency currency* failure found at the run's opening is outside its subject and is reported to the operator separately |
| 3 | chore | commissioned | advice: a chore that homes the performance family, reading CI job wall times and the unit tier's per-module profile on a cadence, each finding leaving as a GHI (Q8) | advise only; drafted after reading `test-consolidation-subtest-sweep` and `scripts/profile_unittest_modules.py` in full, since part of the home may exist; the operator directs admission |
| 4 | control surface, rule, doc, skill, hook | commissioned | (a) `ghi-close` Phase 1 localizes in history (`git bisect run`, the pickaxe read as a count of occurrences) and in code (wolf fences), shrinks with delta's habit, and carries the minimal reproduction into the contract's Acceptance (Q2, Q10); (b) a practice line for removals no verb carries: pickaxe, then the origin and a Chesterton's-fence licence (Q4); (c) the Mikado step in the coordinator's procedure before an order freezes, homed in `gz-repair-pipeline` when RP-12 O8 builds it (Q6); (d) the property form in `.gzkit/rules/tests.md` (Q7); (e) the speed practice, a profile cited in a speed fix and a napkin estimate before a per-item network or subprocess call is built (Q8); (f) six terms to the project glossary when O8 builds it (Q11) | drafted on the operator's go on this row; (c) and (f) wait on O8's surfaces existing |
| 5 | one-shot refactoring | not pursued | — | nothing ruled needs a program: no retrofit of property tests (Q7's form applies as REQs are written), characterization tests not pursued (Q5), and the hexagon's conformance is already a program in its specification's § Present state |
| 6 | no action | commissioned | the bisect verb (Q3); characterization tests (Q5); Hypothesis (Q7); parse, don't validate, already canon | each reason, and its revisit condition, recorded in its entry: the verb on evidence from `ghi-close` comments; characterization tests on a ruling changing DO IT RIGHT #6; Hypothesis on counterexamples too large to read; King's principle held by `docs/governance/hexagonal-architecture.md` |
| 7 | further research | not pursued | — | the run opened no question that needs a run of its own. Knuth's text was not obtained and the *"critical 3%"* stays unchecked; Q8's ruling does not rest on it. Revisit if the operator supplies the paper and it contradicts Q8 |

## Close

**Challenge restated** (2026-12-06, deliberately, at the close). The operator asked how
eleven techniques from a video could help gzkit, and ruled that they help both the agents'
own practice and gzkit as a product. Read against their primary texts, the video departed
from them in detail repeatedly (each departure is recorded in its source entry), and gzkit's own surfaces turned out to have a slot for most of them
already, with no instrument in it: `ghi-author` asks for a defect's origin and 88 of 272
issues say `unknown`; `ghi-close` asks for the failure mechanism and a reproduction and
names no way to find either; an order sequences its tasks before its freeze and no text
says how; a removal records why the thing goes and never what it was for; and the
performance family has no home. The run fills those slots with the search techniques at
fix time (bisect, the pickaxe, the wolf fence, delta's shrinking), Chesterton's fence at
removal, the Mikado method before an order freezes, stdlib properties in the test policy,
and a profile and a napkin estimate for speed. It declines characterization tests, the
bisect verb for now, and Hypothesis, and finds King's principle already canon. Its thesis
is the video's own, read through Gauss: the reasoning that made the error is not trusted
to find it.

**Frontier.** Empty, 2026-12-06, after Q11. What stays unread is named in each source
entry, and none of it would move a disposition: Knuth; the Hypothesis settings docs, moot
after Q7; Feathers's chapter 13, moot after Q5; the Mikado book's § 1.2, the authors' own
recipe read in their other texts; how a guard, test, validator or baseline entry is
removed, which bounds row 1's reach and is the proposal's to read.

**Review.** Written at `docs/rnd/eleven-techniques/review.md`, 2026-12-06. Asked whether
they had read it, the operator, verbatim: *"yes"*.

**Sign-off.** *"fund"* — **fund**, 2026-12-06. Rows 1, 3 and 4 each await the operator's
go on that row; row 4's (c) and (f) also wait on RP-12 O8.

## What this record does not license

No ADR, OBPI, package, GHI, chore, rule or skill change is started by this run. Every row
awaits the operator's go on that row after sign-off, and row 4's (c) and (f) wait also on
RP-12 O8's surfaces. The primary texts the operator supplied stay outside the repository.
