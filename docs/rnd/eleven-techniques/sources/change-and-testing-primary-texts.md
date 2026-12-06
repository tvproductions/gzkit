# Primary texts: four change-and-testing techniques

Source record for the R&D run [`docs/rnd/eleven-techniques.md`](../../eleven-techniques.md).
It covers the four techniques given to this reader: Chesterton's fence, characterization tests, the
Mikado method and property-based testing (QuickCheck and Hypothesis). Read on 2026-12-06. This is a
dated record: it states what each primary text said on that date, quoted, and keeps what the texts
say apart from what the video says about them.

Quotations are short and attributed. Ellipses and bracketed notes are the reader's. Where a text was
read from a scan or a PDF text layer, ligatures and OCR slips were corrected against the page; each
such case is named.

## Chesterton's fence

**Citation.** G. K. Chesterton, *The Thing*, London: Sheed & Ward, 1929; chapter "The Drift from
Domesticity". First US edition: *The Thing: Why I Am a Catholic*, New York: Dodd, Mead & Company,
1930 (copyright page: "Copyright, 1930 By Dodd, Mead and Company, Inc."), pp. 27–28.

**URLs tried, 2026-12-06.**

| URL | Returned |
|-----|----------|
| `https://www.gutenberg.org/ebooks/search/?query=Chesterton+The+Thing` | No edition of *The Thing* (1929). The "The Thing" in *A Miscellany of Men* (ebook 2015) is a different essay. |
| `https://gutenberg.net.au/plusfifty-a-m.html` (Chesterton section) | Project Gutenberg Australia lists many Chesterton titles; *The Thing* is not among them. |
| `https://en.wikisource.org` (pages "The Thing: Why I am a Catholic" and variants) | Page missing. The author page marks the book `copyright-until … 2025`. |
| `https://catalog.hathitrust.org/Record/006060768` (the 1929 Sheed & Ward edition, as listed by The Online Books Page) | HTTP 403 Forbidden, no body |
| `https://archive.org/details/thingwhyiamcatho00ches_0` | **Read.** A scan of the 1930 Dodd, Mead edition contributed by Princeton Theological Seminary Library (collections `Princeton`, `americana`). |

**What was read.** The OCR text (`thingwhyiamcatho00ches_0_djvu.txt`) was used to find the passage. The
passage below was then checked word for word against the page images of pp. 27–28 in the scan's PDF.
The OCR had "T don't" for "I don't" and "‘This" for "This", and it dropped the italic on *do*. The
quotation follows the printed page.

**The fence passage, whole** (pp. 27–28, the chapter's first paragraph and the start of its second):

> In the matter of reforming things, as distinct from deforming them, there is one plain and simple
> principle; a principle which will probably be called a paradox. There exists in such a case a
> certain institution or law; let us say, for the sake of simplicity, a fence or gate erected across a
> road. The more modern type of reformer goes gaily up to it and says, "I don't see the use of this;
> let us clear it away." To which the more intelligent type of reformer will do well to answer: "If
> you don't see the use of it, I certainly won't let you clear it away. Go away and think. Then, when
> you can come back and tell me that you *do* see the use of it, I may allow you to destroy it."
>
> This paradox rests on the most elementary common sense. The gate or fence did not grow there. It was
> not set up by somnambulists who built it in their sleep. It is highly improbable that it was put
> there by escaped lunatics who were for some reason loose in the street. Some person had some reason
> for thinking it would be a good thing for somebody. And until we know what the reason was, we really
> cannot judge whether the reason was reasonable. It is extremely probable that we have overlooked some
> whole aspect of the question, if something set up by human beings like ourselves seems to be
> entirely meaningless and mysterious. There are reformers who get over this difficulty by assuming
> that all their fathers were fools; but if that be so, we can only say that folly appears to be a
> hereditary disease. But the truth is that nobody has any business to destroy a social institution
> until he has really seen it as an historical institution. If he knows how it arose, and what
> purposes it was supposed to serve, he may really be able to say that they were bad purposes, or that
> they have since become bad purposes, or that they are purposes which are no longer served. But if he
> simply stares at the thing as a senseless monstrosity that has somehow sprung up in his path, it is
> he and not the traditionalist who is suffering from an illusion.

On scope, the same paragraph continues (p. 28):

> This principle applies to a thousand things, to trifles as well as true institutions, to convention
> as well as to conviction.

What the text says, read closely. The removal is not forbidden: it is deferred until the reformer can
state the fence's use ("I may allow you to destroy it"). The text also names three outcomes that do
permit removal: the purposes "were bad purposes", "have since become bad purposes", or "are no longer
served". The illustration that follows is the Household or the Home, so the essay applies the principle
to a social institution, not to code.

**Status: read in part.** The chapter's opening and the fence passage were read from page images of the
1930 US edition. The 1929 London first edition was not seen; HathiTrust refused it (403). The rest of
the chapter and the book were not read.

## Characterization tests

**Citations.**

1. Michael C. Feathers, *Working Effectively with Legacy Code*, Upper Saddle River, NJ: Prentice Hall
   PTR (Robert C. Martin Series), ISBN 0-13-117705-2. Copyright page: "Copyright © 2005 Pearson
   Education, Inc." and "First printing, September 2004". Characterization tests are treated in
   Chapter 13, "I Need to Make a Change, but I Don't Know What Tests to Write": the sections
   "Characterization Tests" (p. 186), "Characterizing Classes" (p. 189), "Targeted Testing" (p. 190)
   and "A Heuristic for Writing Characterization Tests" (p. 195), per the publisher's table of contents.
2. Michael Feathers, "Working Effectively With Legacy Code", Object Mentor, Inc., paper dated "Last
   Change: April 9, 2002", "Copyright © 2002, Michael Feathers, All Rights Reserved", 12 pp.
3. Michael Feathers, "Characterization Testing: Writing tests to describe and fix existing code", blog
   post, August 8, 2016.

**URLs tried, 2026-12-06.**

| URL | Returned |
|-----|----------|
| `https://www.oreilly.com/library/view/working-effectively-with/0131177052/pre04.html` (preface) | HTTP 403 Forbidden, no body |
| `https://www.oreilly.com/library/view/working-effectively-with/0131177052/gloss.html` (glossary) | HTTP 403 Forbidden, no body |
| `https://ptgmedia.pearsoncmg.com/images/9780131177055/samplepages/0131177052.pdf` | **Read.** Publisher's (Pearson) sample pages, 56 pp.: front matter, contents, foreword, preface, index. Does not include Chapter 13. |
| `https://ptgmedia.pearsoncmg.com/images/0131177052/samplechapter/0131177052_ch01.pdf` and `…_ch04.pdf` (linked from the InformIT store page) | **Read.** Publisher sample chapters 1 ("Changing Software") and 4 ("The Seam Model"). Neither uses the term "characterization". |
| `https://web.archive.org/web/20031117020107id_/http://www.objectmentor.com:80/resources/articles/WorkingEffectivelyWithLegacyCode.pdf` | **Read.** The Wayback Machine's 2003-11-17 capture of the paper on Feathers's employer's host (`objectmentor.com`, now offline). PDF metadata: created 2002-04-09 from `WorkingEffectivelyWithLegacyCode.doc`. |
| `https://michaelfeathers.silvrback.com/characterization-testing` | **Read.** Feathers's own blog, page footer "© 2026 Michael Feathers". |

**Legacy code as code without tests: the book** (Preface, p. xvi, publisher sample pages):

> In the industry, legacy code is often used as a slang term for difficult-to-change code that we don't
> understand. But over years of working with teams, helping them get past serious code problems, I've
> arrived at a different definition.
>
> To me, legacy code is simply code without tests. I've gotten some grief for this definition.

> Code without tests is bad code. It doesn't matter how well written it is; it doesn't matter how
> pretty or object-oriented or well-encapsulated it is. With tests, we can change the behavior of our
> code quickly and verifiably. Without them, we really don't know if our code is getting better or
> worse.

The same preface first gives a "strict definition" that it then sets aside (p. xv): "Legacy code is code
that we've gotten from someone else."

**Legacy code as code without tests: the 2002 paper** (p. 1, and p. 2):

> The main thing that distinguishes legacy code from non-legacy code is tests, or rather a lack of
> tests.

> … if a system has never been deployed and there is quite a bit of legacy code, i.e, code without
> tests, you can often refactor with relative impunity, bringing things under test as you go.

**Before the term: "test coverings" (2002 paper, p. 2).** The 2002 paper does not use the phrase
"characterization test". It names the idea "test coverings":

> A ''test covering'' is a set of tests used to introduce an invariant on a code base. … The key thing
> is that correct behavior is defined by what the set of classes did yesterday, not by any external
> standard of correctness.

On behaviour that may be wrong (p. 2):

> We can produce the most value working backwards: build the invariant first, then refactor to make the
> code clear. If we discover that the results from our test covering are not what the system should
> calculate, we can deal with that as a separate issue. The primary goal is to get that invariant
> before refactoring or adding new behavior.

The verb appears once (p. 10): "Remember that correctness, at this point in time, is just how the system
behaves currently. … the goal is simply to characterize the existing behavior of the code and sense when
changes invalidate it".

**Characterization testing in Feathers's own words: the 2016 blog post.**

> Most types of testing have the quality of being about correctness. We test our code to see that it is
> doing what we want it to do. This assumes that we know what it is supposed to do … What if we don't?

On pinning behaviour that may be wrong:

> It's a trick question. The context determines whether this is or isn't correct behavior. When you
> write characterization tests, you often discover behavior you weren't aware of. … However, if you
> haven't determined that the behavior you've uncovered is a bug, it's often a good idea to leave the
> test in place. This highlights the key difference between characterization testing and other forms
> of testing. The purpose of characterization testing is to document your system's actual behavior,
> not check for the behavior you wish your system had.

> When a system goes into production, in a way, it becomes its own specification. We need to know when
> we are changing existing behavior regardless of whether we think it's right or not.

> We can revisit our tests periodically to tighten up their conditions as we decide what the behavior
> should be at each level of our systems.

On procedure: "supplying a dummy expectation value, and then running the test to find the actual value",
which the post sums up as "Start with a test named 'x'."

**Status: read in part.** The book's preface and its contents pages were read from the publisher's
sample pages; the 2002 paper and the 2016 blog post were read in full. **The book's own definition of a
characterization test (Chapter 13, pp. 185–196) was not obtained.** O'Reilly refused (403), and the
publisher's samples do not include that chapter. The wording "a test that characterizes the actual
behavior of a piece of code", which secondary sites attribute to the book, is therefore unverified here.
That chapter must come from the operator, for example from a copy of the book.

## The Mikado method

**Citations.**

1. Ola Ellnestam and Daniel Brolund, *The Mikado Method*, Shelter Island, NY: Manning, 2014 (Chapter 1,
   "Meet the Mikado Method": §1.1 "What is the Mikado Method?", §1.2 "The Mikado Method recipe").
2. Ola Ellnestam and Daniel Brolund, "What is the Mikado Method?", *Methods & Tools*, Fall 2013. The
   magazine states: "This article is based on The Mikado Method … This content is being reproduced here
   by permission from Manning Publications", and "In this article, based on chapter 1 of The Mikado
   Method …".
3. Ola Ellnestam, "Introduction to The Mikado Method", blog post on the authors' site *Home of the Mikado
   Method*, December 9, 2009.
4. Daniel Brolund and Ola Ellnestam, *The Mikado Method* (site), "© 2014 Daniel Brolund and Ola
   Ellnestam".

**URLs read, 2026-12-06.**

| URL | Returned |
|-----|----------|
| `https://mikadomethod.info/` and `https://mikadomethod.info/tool.html` | **Read.** The authors' site. |
| `https://www.manning.com/preview/the-mikado-method/chapter-1` → `https://livebook.manning.com/book/the-mikado-method/chapter-1` | **Read, preview only.** Manning's free preview shows the chapter's opening two paragraphs and the section headings 1.1–1.3. The text of §1.2, the recipe, is not in the preview. |
| `https://www.methodsandtools.com/archive/mikado.php` | **Read.** The authors' 2013 article, an excerpt of Chapter 1 printed by permission of Manning. |
| `https://mikadomethod.wordpress.com/2009/12/09/introduction-to-the-mikado-method/` | **Read.** The authors' blog. |

**What the method is** (authors' site):

> The Mikado Method is a process for surfacing hard-to-see dependencies in a codebase. It is very useful
> when you are trying to change a codebase, eliminate technical debt and get things done while keeping
> focus on creating business value.

> To help keeping track of the changes to be made, you create a Mikado Graph, the map to your
> restructuring journey.

**The four concepts and the graph** (Methods & Tools excerpt of Chapter 1):

> There are four basic and well-known concepts that summarize the "process" of the Mikado Method: Set a
> goal, Experiments, Visualization, and Undo.

> After you clearly state the goal, write it down. The goal serves two purposes: 1) represents a
> starting point for the change 2) determines if the method has achieved success or not.

> In the context of the Mikado Method you use experiments to change the code so that you can see what
> parts of the system that breaks. Whatever is breaking gives you feedback on what types of
> prerequisites are needed before you can actually do that change.

> Beside the changes to your codebase, the map is the only artifact of the Mikado Method. A refactoring
> map is the goal plus all the prerequisites of that goal, and it tells us what our next step is.

**The revert ("undo") step** (same source):

> In the Mikado method, you'll always visualize your prerequisites, and then undo your breaking changes.
> This process, experiments, visualization, and undo, is iterated for each of the prerequisites. In
> order for the experiments to be meaningful, the code needs to be in a known working state when the
> experiments start.

> Of these four concepts, the undo part is what people struggle with the most, because at first,
> undoing feels very unintuitive and wasteful. It's not waste, it is an important part of the learning.

**The naive attempt and leaves-first order** (2009 blog post):

> To do that, you naively start with the thing you want to achieve and draw that on your Mikado Graph,
> typically a business goal. Try to implement that change. If that goes all well, you are done.
> Check-in. Congratulations!
>
> In most cases, however, you end up with compiler errors or tests that don't run. Examine the errors
> and failed test and come up with measures that would have prevented those errors or test failures.
> … Those measures become sub-goals to you business goal. Draw them on the graph as well, with arrows
> pointing from the business goal to the sub-goals. Revert the code to the previous working version.

> In the end, you can actually implement a leaf sub-goal while the application still works. … By doing
> the refactorings from the leaves and in the opposite direction of the dependency arrows, you will
> eventually achieve your set out business goal.

On the name (same post): "When we presented this method at SDC2009, Laurent Bossavit suggested that this
dependency graph and dependent refactorings had great similarities with how the Mikado Game is played. …
we now call it The Mikado Method and the dependency graph is called The Mikado Graph, as suggested by
Laurent."

**Status: read in part.** The authors' site, their 2009 post and their 2013 Chapter-1 excerpt were read
in full. The book's own recipe (§1.2) was not obtained: Manning's preview stops at the section headings.
The goal, naive attempt, prerequisites, revert and leaves-first order are all quoted above from the
authors' own writing, but from the blog post and article, not from the 2014 book. The book's recipe text
must come from the operator if the run needs the book's exact wording.

## Property-based testing (QuickCheck and Hypothesis)

**Citations.**

1. Koen Claessen and John Hughes, "QuickCheck: A Lightweight Tool for Random Testing of Haskell
   Programs", *ICFP '00: Proceedings of the Fifth ACM SIGPLAN International Conference on Functional
   Programming*, Montreal, 2000, pp. 268–279. DOI 10.1145/357766.351266. (Reprinted in *SIGPLAN
   Notices* 46(4), 2011, DOI 10.1145/1988042.1988046.)
2. John Hughes, "Specification Based Testing with QuickCheck (Tutorial Talk)", abstract and short
   biography, FMCAD 2011.
3. John Hughes, "Experiences with QuickCheck: Testing the Hard Stuff and Staying Sane", in *A List of
   Successes That Can Change the World*, LNCS 9600, Springer, 2016. DOI 10.1007/978-3-319-30936-1_9.
4. John Hughes, "QuickCheck Testing for Fun and Profit", PADL 2007, DOI 10.1007/978-3-540-69611-7_1.
   **Not obtained** (see below).
5. Hypothesis: README of `HypothesisWorks/hypothesis`, its `LICENSE.txt`, the documentation at
   `hypothesis.readthedocs.io`, and PyPI metadata (version 6.170.29 on the read date).

**URLs tried, 2026-12-06.**

| URL | Returned |
|-----|----------|
| `https://www.cse.chalmers.se/~rjmh/QuickCheck/` | **Read.** Hughes's own page for the original Haskell QuickCheck. It links the paper as `http://www.md.chalmers.se/~koen/Papers/quick.ps`. |
| `http://www.md.chalmers.se/~koen/Papers/quick.ps` | DNS failure (`getaddrinfo ENOTFOUND www.md.chalmers.se`). The author-hosted copy is gone. |
| `https://dl.acm.org/doi/pdf/10.1145/357766.351266` | HTTP 403 Forbidden, a Cloudflare "Just a moment..." challenge page |
| `https://research.chalmers.se/en/publication/155860` and `/237427` | Catalogue records only; DOI links, no full text |
| `https://www.cs.tufts.edu/comp/150FP/archive/john-hughes/quick.pdf` | **Read.** A university course archive copy (Tufts COMP 150FP), not author-hosted. The first page carries the ACM permission notice and "ICFP '00, Montreal, Canada. Copyright 2000 ACM 1-58113-202-6/00/0009". It reads as the published version. Text from the PDF text layer; the ligatures "fi", "ff" and "ffi" it drops are restored below. |
| `https://www.cs.utexas.edu/~hunt/FMCAD/fmcad11/papers/inv8.pdf` | **Read.** FMCAD 2011 tutorial abstract and biography, conference-hosted. |
| `http://publications.lib.chalmers.se/records/fulltext/232550/local_232550.pdf` | **Read.** Chalmers Publication Library full text of the 2016 paper (linked from research.chalmers.se record 232550). |
| `https://link.springer.com/content/pdf/10.1007/978-3-540-69611-7_1.pdf` (PADL 2007) | HTTP 200 with an HTML "Client Challenge" page, not the PDF. A search showed a copy through a third-party library proxy; it was not used. |
| `https://raw.githubusercontent.com/HypothesisWorks/hypothesis/master/README.md` | **Read.** |
| `https://github.com/HypothesisWorks/hypothesis/blob/master/LICENSE.txt` (via `gh api`) | **Read.** |
| `https://hypothesis.readthedocs.io/en/latest/` and `…/glossary.html` | **Read.** |
| `https://pypi.org/pypi/hypothesis/json` | **Read.** |

**What QuickCheck is** (Claessen and Hughes 2000, abstract):

> QuickCheck is a tool which aids the Haskell programmer in formulating and testing properties of
> programs. Properties are described as Haskell functions, and can be automatically tested on random
> input, but it is also possible to define custom test data generators.

> Properties are normally written in the same module as the functions they test, where they serve also
> as checkable documentation of the behaviour of the code. (§1)

How a failure is reported in 2000 (§2.1):

> The function quickCheck takes a law as a parameter and applies it to a large number of randomly
> generated arguments … reporting "OK" if the result is True in every case.
>
> If the law fails, then quickCheck reports the counterexample.

The example output in §2.1 is "Falsifiable, after 1 tests:" followed by the arguments found.

**Did the 2000 paper have shrinking?** Not as a feature of the tool. The paper's one mechanism toward
small counterexamples is growing the size bound across a run (§3.2):

> We do vary the size between different test cases: we begin testing each property on small test
> cases, and then gradually increase the size bound as testing progresses. … It also makes it more
> likely that we will find a small counter example to a property, if there is one.

Shrinking appears only as a user's own extension, reported in the case study of Andy Gill's
pretty-printing library (§5.4):

> Sometimes, the counter examples found are very large, and it is difficult to go back to the property
> and understand why it is a counter example. … Gill extended the Arbitrary class with a new method
>
> `smaller :: a -> [a]`
>
> which is intended to return a list of smaller, but similar values to its argument — for example,
> direct subtrees. He adapted the quickCheck function so that when a counter example is found, it tries
> to find a smaller one using this function. In some cases much smaller counterexamples were found,
> greatly reducing the time to understand the bug found.

The paper's Conclusions (§7) list its contributions: the embedded property language, type-based default
generators, the generator language and size control. Shrinking is not among them. The word "shrink" does
not occur in the paper.

**Shrinking in Hughes's later accounts.** FMCAD 2011 abstract:

> QuickCheck is a tool which tests software against a formal specification, reporting discrepancies as
> minimal failing examples. … If a failing test case is found, QuickCheck "shrinks" it by searching for
> smaller, but similar test cases that also fail, terminating with a minimal example that cannot be
> shrunk further.

2016 paper, §2:

> Minimal failing test cases make debugging easy. They are often much smaller than the first failing
> one found. We think of shrinking as "extracting the signal from the noise".

The 2016 paper also explains the name (§2): "Since properties are fundamental here, we call the general
approach 'property-based testing', rather than 'model-based testing' which is a better-established
term."

**Origin and date.** FMCAD 2011, "Short Biography" (written in the third person; whether Hughes wrote it
himself is not stated):

> He and Koen Claessen began work on QuickCheck in 1998—initially just for fun—and published the first
> paper on it in 2000. In 2006, he and Thomas Arts founded Quviq AB to commercialize the QuickCheck
> approach … In 2010, the first QuickCheck paper received the ACM SIGPLAN award for the Most
> Influential Paper of ICFP 2000.

2016 paper, abstract and §1: "QuickCheck is a random testing tool that Koen Claessen and I invented";
"QuickCheck was first developed in Haskell by Koen Claessen and myself (Claessen and Hughes, 2000)". A
web-search summary said the PADL 2007 paper dates the work to 1999. That paper was not obtained, so the
claim is unverified here.

**Hypothesis.** README (repository `HypothesisWorks/hypothesis`, master), whose opening sentences the
documentation front page repeats:

> Hypothesis is the property-based testing library for Python. With Hypothesis, you write tests which
> should pass for all inputs in whatever range you describe, and let Hypothesis randomly choose which of
> those inputs to check - including edge cases you might not have thought about.

On shrinking (README):

> In addition, when Hypothesis does find a bug, it doesn't just report any failing test case — it
> reports the simplest possible one. This makes property-based tests a powerful tool for debugging, as
> well as testing.

Glossary, "minimal failing test case": "The failing test case which has been fully shrunk (minimized) by
Hypothesis."

Licence (`LICENSE.txt`):

> Copyright (c) 2013, David R. MacIver
>
> All code in this repository except where explicitly noted otherwise is released under the Mozilla
> Public License v 2.0.

PyPI's `license_expression` is `MPL-2.0`. GitHub's licence detector reports `NOASSERTION` for the same
file, which has a preamble before the licence. The file also says: "Some code in this repository comes
from other projects. Where applicable, the original copyright and license are noted …". The
documentation pages read here do not mention QuickCheck.

**Status.** QuickCheck 2000 paper: **read in full** (all 12 pages, from a course-archive copy; the author
copy is dead and ACM refused). FMCAD 2011 abstract: **read in full**. Hughes 2016: **read in part**
(abstract, §§1–2 and the shrinking passages). Hughes 2007 PADL: **not obtained** (Springer served a
challenge page). Hypothesis README, licence, docs front page and glossary entry: **read in part**. If
the run needs the PADL 2007 text or the ACM copy of the 2000 paper, the file must come from the
operator.

## What the video says that the source does not

Each line names the video's claim, then what the primary text shows.

1. **"Chesterton, *The Thing*, 1929."** Consistent with the bibliography. The Online Books Page lists
   "The thing (S[heed] & W[ard], 1929)", and the chapter "The Drift from Domesticity" opens with the
   fence. The 1929 printing itself was not seen (HathiTrust 403); the text was read in the 1930 US
   edition. The source's principle is narrower than "never remove a fence". Removal waits until the
   reformer can state the fence's use, and the text names three findings that justify removal: the
   purposes were bad, have become bad, or are no longer served.
2. **"Feathers 2004 defines legacy code as code without tests."** Supported, with two refinements. The
   book's first printing is September 2004 and its copyright page reads 2005. The preface says "To me,
   legacy code is simply code without tests", and it offers this as Feathers's own definition, set
   against a "strict definition" ("code that we've gotten from someone else"). The idea predates the
   book: Feathers's 2002 Object Mentor paper already says "legacy code, i.e, code without tests".
3. **"Characterization tests lock in current behaviour even if wrong."** Partly supported, and stated
   more strongly than the sources state it. Feathers's own words are conditional: "if you haven't
   determined that the behavior you've uncovered is a bug, it's often a good idea to leave the test in
   place" (2016). He also says the tests may later be tightened "as we decide what the behavior should
   be". The 2002 paper treats wrong results as "a separate issue", to be handled after the invariant is
   in place. The 2002 paper calls these tests "test coverings", not "characterization tests". The book's
   own Chapter 13 definition was not obtained, so the claim is not checked against the 2004 text itself.
4. **"Mikado: write the goal, try naively, note what broke as prerequisites, revert completely, work
   leaves-first."** Supported in substance by the authors' own 2009 post and 2013 article. Two nuances
   follow. The authors' word is "revert the code to the previous working version" or "undo your breaking
   changes"; "completely" is the video's. The authors also present the method as four concepts (goal,
   experiments, visualization, undo), which the video's five-step list compresses. The 2014 book's recipe
   (§1.2) was not read.
5. **"QuickCheck by Claessen and Hughes at Chalmers."** Supported: the 2000 paper's title block names
   both at Chalmers University of Technology.
6. **"Started 1998 'just for fun'."** Supported by the FMCAD 2011 biography: "began work on QuickCheck in
   1998—initially just for fun". The biography is third person, and a search summary reports that the
   PADL 2007 paper (not obtained) gives 1999. Treat the start year as 1998 on one primary-adjacent
   source, not settled.
7. **"Paper 2000."** Supported: ICFP '00, Montreal, ACM copyright 2000.
8. **"QuickCheck shrinks failures to the smallest failing example."** True of later QuickCheck, not of
   the 2000 tool, and "smallest" overstates it.
   - The 2000 paper reports "the counterexample" first found. It relies on growing test size to make a
     small counterexample "more likely", and it mentions shrinking only as Andy Gill's own extension
     (`smaller :: a -> [a]`) in a case study.
   - Hughes's later accounts (2011, 2016) describe shrinking as a core feature. They state its result as
     "a minimal example that cannot be shrunk further", a local minimum under the shrink steps, not a
     guaranteed globally smallest case. The 2016 paper's wording is "searching for the smallest similar
     test that also fails".
   - The 2007 PADL paper, which may date shrinking's entry into the tool, was not obtained.
9. **"Hypothesis is the well-known Python library."** The README calls it "the property-based testing
   library for Python". "Well-known" was not checked against any source. The licence is MPL-2.0 (the
   `LICENSE.txt` header; PyPI `MPL-2.0`). Hypothesis's own claim is stronger than QuickCheck's 2011
   wording: it "reports the simplest possible one".
