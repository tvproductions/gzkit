# Eleven techniques — the account for review

> A view over [`../eleven-techniques.md`](../eleven-techniques.md), written 2026-12-06 for
> the operator to read before sign-off. It holds no authority: where it and the record
> differ, the record stands.

## The problem

You pasted a video's eleven techniques and asked *"how can these help gzkit?"*, then ruled
that they help both the agents' own practice and gzkit as a product (Q1, *"both"*).

The video is a secondary account. Its primary texts were read before any mapping was put.
Two were refused by their hosts and supplied by you or left unread: Gauss you supplied;
Knuth was not obtained. The video departs from its sources at several points: the
896-line page fell in 57 test runs, not 139; `git log -S` finds a change in the *number*
of occurrences, not every add or remove; the 2000 QuickCheck had no shrinking; Feathers
keeps a pinned behaviour only *"if you haven't determined that the behavior you've
uncovered is a bug"*; and Gauss's fence goes *"along any convenient natural line"*, not
in the middle.

Read against gzkit, most techniques landed on a slot gzkit already has with no instrument
in it:

- `ghi-author` asks for a defect's origin and allows `unknown`: 88 of 272 issues carrying
  the line say `unknown` (measured 2026-12-06).
- `ghi-close` asks for the failure mechanism and prefers a reproduction, and names no way
  to find either; *"repeated reopening is a trigger to change method"* names no method.
- An order sequences its tasks before its freeze (the repair-work-organization level
  table) and no text says how.
- A removal records why the thing goes (`--reason`) and never what it was for.
- The performance family has *"no tracking locus"* (#1426, in its own words).

## The model, as ruled

| Q | Technique | Ruling | Your words |
|---|---|---|---|
| 1 | all eleven | they help the agents' practice and the product both | *"both"* |
| 2 | bisect, delta debugging, the pickaxe | at fix time, in `ghi-close`, not at filing | *"b"* |
| 3 | bisect | no receipt-producing verb yet; decide after the step is used | *"c"* |
| 4 | Chesterton's fence | a removal says what the thing was for: in the verbs that take a reason, and as practice where no verb exists | *"b"* |
| 5 | characterization tests | not adopted; a refactor of uncovered code admits its REQs first | *"a"* |
| 6 | the Mikado method | the coordinator's practice before an order freezes, fitting ruling 46 | *"A"* |
| 7 | property-based testing | stdlib only: a REQ-derived property over seeded generated inputs | *"B"* |
| — | parse, don't validate | already canon in the hexagonal specification; not put | — |
| 8 | flame graphs, latency numbers | a profile and a napkin estimate as practice, and a home for the performance family | *"B"* |
| 9 | the wolf fence | you supplied Gauss's paper | the file's path |
| 10 | the wolf fence | the in-code half of the fix-time localization | *"A"* |
| 11 | *fence* | *Chesterton's fence* and *wolf fence* always in full; bare *fence* keeps gzkit's sense | *"A"* |

You took the agent's recommendation on Q1, Q4, Q6, Q7, Q8, Q10 and Q11, and departed from
it on Q2 (filing stays as it is), Q3 (no verb yet) and Q5 (no characterization tests).

## The names, with their standing

All held in the record until the project glossary exists (RP-12 ruling 301).

| Term | Standing | Source |
|---|---|---|
| Chesterton's fence; its three licences *bad*, *became bad*, *no longer served* | ruled (Q4, Q11) | Chesterton, *The Thing*, read in the 1930 edition |
| wolf fence | ruled (Q10, Q11) | Gauss 1982, read in full |
| fence (bare) | gzkit's existing sense, unchanged (Q11) | gzkit canon |
| Mikado graph, prerequisite, undo | ruled (Q6) | Ellnestam and Brolund, their site, post and article |
| property, counterexample | ruled (Q7) | Claessen and Hughes 2000, read in full |
| flame graph | sourced, kept as a picture; no renderer adopted | Gregg, his own pages |
| critical 3% | **unsourced**: Knuth not obtained | the video only |

## What each row produces

1. **Proposed, not initiated:** a removal verb that takes a reason also takes the removed
   thing's origin and one licence from the closed set of three. `gz content retire` is the
   case read. Its reach to other verbs waits on reading how guards, tests, validators and
   baseline entries are removed.
2. **Not pursued:** no defect in the run's subject needs a GHI.
3. **Advice:** a chore that homes the performance family (CI job times and the unit
   tier's per-module profile, on a cadence, findings out as GHIs), drafted after reading
   the existing profiler chore and script in full.
4. **Drafts, on your go:** (a) the `ghi-close` localization step: bisect, the pickaxe and
   wolf fences, then shrinking, the minimal reproduction into the contract; (b) the
   removal practice line; (c) the Mikado step, in `gz-repair-pipeline` once O8 builds it;
   (d) the property form in `tests.md`; (e) the speed practice; (f) six terms to the
   glossary once O8 builds it.
5. **Not pursued:** no one-shot program is needed.
6. **No action, with revisit conditions:** the bisect verb, characterization tests,
   Hypothesis, and King's principle (already canon).
7. **Not pursued:** no follow-on run. Knuth stays unread; Q8 does not rest on it.

## Three things to know before you sign

- **Most of row 4 stays advisory.** The `ghi-close` step, the removal practice, the Mikado
  step and the speed practice are skill and rule text with no witness. Q3's ruling makes
  that deliberate for the search step: build the verb only if its use shows the text is
  not enough. Row 1 is the one place a removal becomes checked.
- **Two drafts depend on O8.** The Mikado step's home and the glossary do not exist until
  RP-12 O8 builds them, so (c) and (f) land with O8 or after it.
- **Row 1's reach is unread.** The run read one removal verb. How gzkit removes a guard, a
  test, a validator or a baseline entry was not read, so the proposal names one verb and
  says the rest is to be read, rather than claiming a family.
