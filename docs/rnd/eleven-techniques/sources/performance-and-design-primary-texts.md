# Primary texts: performance and design techniques

Source record for the R&D run `docs/rnd/eleven-techniques.md`. It covers four of the
eleven techniques: Knuth's 3%, flame graphs, latency numbers, and parse-don't-validate.
Every source was read on 2026-12-06. Quotations are verbatim and kept short. Where a host
refused retrieval, the refusal is recorded exactly and the text is marked as one the
operator must supply. No mirror of uncertain provenance was used.

Retrieval note: page text was obtained through a fetch tool that returns extracted text.
The PDF slide decks were downloaded from their hosts and read page by page as images. A
direct `curl` of the pages was refused by this session's permission check, so no raw HTML
was diffed against the quotations below.

## Knuth's 3% (premature optimization)

- **Citation:** Donald E. Knuth, "Structured Programming with *go to* Statements", *ACM
  Computing Surveys* 6(4), December 1974, pp. 261–301. DOI 10.1145/356635.356640.
  Bibliographic data confirmed from the Crossref record
  (`https://api.crossref.org/works/10.1145/356635.356640`, read 2026-12-06), which gives
  the license as the ACM copyright policy, not an open-access licence.
- **URLs tried (2026-12-06):**
  - `https://dl.acm.org/doi/10.1145/356635.356640` returned **HTTP 403 Forbidden**, with no body.
  - `https://dl.acm.org/doi/pdf/10.1145/356635.356640` returned **HTTP 403 Forbidden**, with no body.
- **Author-hosted copy:** none found. Knuth does not host this paper. It was reprinted as
  a chapter of Knuth, *Literate Programming* (CSLI, 1992), which was not available here.
- **Quotations:** none. The p. 268 passage could not be read, so nothing is quoted.
  Quoting it from memory or from a secondary page would present something said *about*
  the text as the text itself.
- **Status: NOT OBTAINED.** The operator must supply the file (the ACM DL PDF, or the
  *Literate Programming* reprint). Check these points on p. 268: (a) the exact wording
  of the "premature optimization" sentence and the "97%" clause; (b) the "critical 3%"
  sentence; (c) the sentences that follow on measurement tools and on where programmers'
  intuitive guesses fail.

## Flame graphs (Brendan Gregg)

- **Citations:**
  - Brendan Gregg, "Flame Graphs", author's site, `https://www.brendangregg.com/flamegraphs.html`.
  - Brendan Gregg, "The Flame Graph", *ACM Queue* 14(2), March 2016, pp. 91–110, DOI
    10.1145/2927299.2927301 (metadata from the Crossref record, read 2026-12-06). It was
    republished in *Communications of the ACM* 59(6), June 2016.
  - Brendan Gregg, "Visualizing Performance with Flame Graphs", USENIX ATC 2017 slides,
    hosted on the author's site at `https://www.brendangregg.com/Slides/USENIX_ATC2017_flamegraphs`.
- **URLs read (2026-12-06):** `https://www.brendangregg.com/flamegraphs.html` (author's
  page, read; Origin section and axis definitions extracted). The ATC 2017 slides were
  read, through extracted text.
- **Refused or unavailable (2026-12-06):**
  - `https://queue.acm.org/detail.cfm?id=2927301` returned **HTTP 403 Forbidden**.
  - `https://cacm.acm.org/research/the-flame-graph/` returned **HTTP 403 Forbidden**.
  - `https://www.brendangregg.com/blog/2011-12-16/flame-graphs.html` returned **HTTP 404**.
  - `https://dtrace.org/blogs/brendan/2011/12/16/flame-graphs/` gave a **301** redirect to
    `http://brendan.dtrace.org/2011/12/16/flame-graphs/`, which failed with **"certificate
    has expired"**. The fetch was not retried over an insecure channel.
  - `https://www.brendangregg.com/Slides/LISA13_Flame_Graphs.pdf` was **too large for
    the fetch tool** (over 10 MiB). It was not read.

**Origin.** These are from the author's page, Origin section:

> I invented flame graphs when working on a MySQL performance issue and needed to understand CPU usage quickly and in depth.

> The regular profilers/tracers had produced walls of text, so I was exploring visualizations.

> I ditched time on the x-axis and reordered samples to maximize frame merging.

> Since it resembled flames, it quickly became known as flame graphs.

On dating, the author's page says:

> Flame graphs were released in Dec 2011.

The Origin section gives no year for the invention itself and no CPU percentage.

**Axes and width.** These are from the author's page:

> The x-axis shows the stack profile population, sorted alphabetically (it is not the passage of time).

> the y-axis shows stack depth, counting from zero at the bottom.

> The wider a frame is is, the more often it was present in the stacks.

("is is" is in the original.)

> The top edge shows what is on-CPU, and beneath it is its ancestry.

From the USENIX ATC 2017 slides (author-hosted). The "Kc" in the slide text is a PDF
text-extraction artefact for "ti", kept as extracted:

> x-axis: alphabeKcal stack sort, to maximize merging

> Flame graphs: x-axis is population (maximize merging)

That slide contrasts flame graphs with flame charts, where "x-axis is time."

> Widths are proporKonal to presence in samples

**What stdlib Python offers.** gzkit targets Python 3.14+. The unversioned docs URL
(`/3/`) now serves 3.15.2, so both versions were read.

- `https://docs.python.org/3.14/library/profile.html`, "The Python Profilers — Python 3.14.10 documentation", read 2026-12-06:

  > cProfile is recommended for most users; it's a C extension with reasonable overhead that makes it suitable for profiling long-running programs.

  > In contrast, statistical profiling (which is not done by this module) randomly samples the effective instruction pointer, and deduces where time is being spent.

  > The profiler modules are designed to provide an execution profile for a given program, not for benchmarking purposes (for that, there is timeit for reasonably accurate results).

- `https://docs.python.org/3.14/howto/perf_profiling.html`, "Python support for the Linux `perf` profiler — Python 3.14.10 documentation", read 2026-12-06:

  > Since Python 3.12, the interpreter can run in a special mode that allows Python functions to appear in the output of the perf profiler.

  > perf profiling support can be enabled either from the start using the environment variable PYTHONPERFSUPPORT or the -X perf option, or dynamically using sys.activate_stack_trampoline() and sys.deactivate_stack_trampoline().

  > Support for the perf profiler is currently only available for Linux on select architectures.

  This page does not mention flame graphs.

- `https://docs.python.org/3/howto/perf_profiling.html`, which serves 3.15.2 (read 2026-12-06), widens platform support:

  > Support for profiling is available on Linux and macOS on select architectures. Perf is available on Linux, while samply can be used on both Linux and macOS. samply support on macOS is available starting from Python 3.15.

- `https://docs.python.org/3/library/profiling.sampling.html`, 3.15.2 (read 2026-12-06). It is marked "Added in version 3.15.":

  > The profiling.sampling module, named Tachyon, provides statistical profiling of Python programs through periodic stack sampling.

  > The flame graph visualization shows call stacks as nested rectangles, with width proportional to time spent.

  The 3.15 `profile` page says `profile` is "deprecated and will be removed in Python 3.17" and that `cProfile` "remains available as a backward-compatible alias to `profiling.tracing`".

- **Status:** The author's page and the ATC 2017 slides were **read in part**: the Origin
  section, the axis definitions and the article links. The ACM Queue and CACM article
  "The Flame Graph" was **refused (403)**, so its origin narrative must come from the
  operator. The 2011 blog post was **not obtained**. The Python docs were **read in part**
  (the relevant sections).

## Latency numbers every programmer should know (Dean; Norvig)

- **Citations:**
  - Jeff Dean, "Designs, Lessons and Advice from Building Large Distributed Systems",
    keynote, LADIS 2009. Slides are hosted by the workshop at
    `https://www.cs.cornell.edu/projects/ladis2009/talks/dean-keynote-ladis2009.pdf`.
  - Jeff Dean, "Software Engineering Advice from Building Large-Scale Distributed
    Systems", Stanford (CS295) talk. Slides are hosted by Google at
    `https://static.googleusercontent.com/media/research.google.com/en//people/jeff/stanford-295-talk.pdf`.
    No date appears on the slides that were read.
  - Jeff Dean, "Building Software Systems at Google and Lessons Learned", Stanford, 2010.
    Slides are hosted by Google at
    `https://static.googleusercontent.com/media/research.google.com/en//people/jeff/Stanford-DL-Nov-2010.pdf`.
    The year comes from the file name and from slide 3's title, "Google Web Search: 1999
    vs. 2010".
  - Peter Norvig, "Teach Yourself Programming in Ten Years", `https://norvig.com/21-days.html`
    (footer: "Peter Norvig (Copyright 2001—2014)").
- **Read 2026-12-06:** all four URLs above.

**Dean, LADIS 2009, slide 24, "Numbers Everyone Should Know", as given on the slide:**

```text
L1 cache reference                            0.5 ns
Branch mispredict                               5 ns
L2 cache reference                              7 ns
Mutex lock/unlock                              25 ns
Main memory reference                         100 ns
Compress 1K bytes with Zippy                3,000 ns
Send 2K bytes over 1 Gbps network          20,000 ns
Read 1 MB sequentially from memory        250,000 ns
Round trip within same datacenter         500,000 ns
Disk seek                              10,000,000 ns
Read 1 MB sequentially from disk       20,000,000 ns
Send packet CA->Netherlands->CA       150,000,000 ns
```

The slide carries no attribution to Norvig.

The Stanford CS295 deck has a slide 13, also titled "Numbers Everyone Should Know". Its
L1 cache reference, round trip within the same datacenter and CA->Netherlands->CA rows
match the LADIS slide (0.5 ns; 500,000 ns; 150,000,000 ns). Other rows differ:
"Mutex lock/unlock 100 ns" and "Compress 1K bytes with Zippy 10,000 ns". It adds "Read 1
MB sequentially from network 10,000,000 ns" and gives "Read 1 MB sequentially from disk
30,000,000 ns". This slide carries no attribution to Norvig either.

For the Stanford 2010 deck, slides 1–3 and 58–66 were read. The "Numbers" slide was not
among them, so whether that deck carries the table is **unverified**.

**Norvig's table.** The introduction reads:

> Approximate timing for various operations on a typical PC:

Rows as given:

> execute typical instruction — 1/1,000,000,000 sec = 1 nanosec
> fetch from L1 cache memory — 0.5 nanosec
> branch misprediction — 5 nanosec
> fetch from L2 cache memory — 7 nanosec
> Mutex lock/unlock — 25 nanosec
> fetch from main memory — 100 nanosec
> send 2K bytes over 1Gbps network — 20,000 nanosec
> read 1MB sequentially from memory — 250,000 nanosec
> fetch from new disk location (seek) — 8,000,000 nanosec
> read 1MB sequentially from disk — 20,000,000 nanosec
> send packet US to Europe and back — 150 milliseconds = 150,000,000 nanosec

The table has no "round trip within datacenter" row. The page gives no date for the table
itself, only the footer copyright range of 2001–2014.

- **Status:** The LADIS 2009 slides were **read in full** (the deck was read through slide
  30, which includes the table). The CS295 deck was **read in part** (slides 1–20, which
  include the table). The Stanford 2010 deck was **read in part** and the table was not
  located. Norvig's page was **read in part** (the table and its introduction).

## Parse, don't validate (Alexis King)

- **Citation:** Alexis King, "Parse, don't validate", blog post, 2019-11-05,
  `https://lexi-lambda.github.io/blog/2019/11/05/parse-don-t-validate/` (author's own blog).
- **URL read:** the URL above, on 2026-12-06.
- **Section headings, in order:** "The essence of type-driven design"; "The realm of
  possibility"; "Turning partial functions total"; "Managing expectations"; "Paying it
  forward"; "The power of parsing"; "The danger of validation"; "Parsing, not validating,
  in practice"; "Recap, reflection, and related reading".

**What a parser is:**

> Consider: what is a parser? Really, a parser is just a function that consumes less-structured input and produces more-structured output.

**What validation discards and parsing keeps:**

> the difference between validation and parsing lies almost entirely in how information is preserved

> … while `validateNonEmpty` just throws it away.

(This is the closing clause of a longer sentence, which contrasts it with `parseNonEmpty`.)

> which preserves (in the type system!) the knowledge that the list really is non-empty

The article does not use the word "forgets". The only use of "forget" refers to a
fragile check: "However, this check is fragile: it's extremely easy to forget."

**Where to parse.** This is from "Parsing, not validating, in practice":

> Use a data structure that makes illegal states unrepresentable.

> Push the burden of proof upward as far as possible, but no further.

> Ideally, this should happen at the boundary of your system, before *any* of the data is acted upon.

> Let your datatypes inform your code, don't let your code control your datatypes.

**Against shotgun parsing.** The article quotes the LangSec paper and then says:

> Parsing avoids this problem by stratifying the program into two phases—parsing and execution—where failure due to invalid input can only happen in the first phase.

On the parsing libraries it cites:

> they sit on the boundary between your Haskell application and the external world

- **Status: READ IN PART.** The page was fetched in full, and the definitional and
  practice passages listed above were extracted and quoted.

## What the video says that the source does not

Each claim below is checked only against the primary texts above.

1. **Knuth 1974: "forget about small efficiencies, say about 97% of the time" and "not
   pass up our opportunities in that critical 3%".** This is **unverified**, because the
   primary text was refused (ACM DL 403). The wording is neither confirmed nor refuted
   here. The operator must supply p. 268.
2. **Gregg invented flame graphs in 2011.** The author's page says flame graphs "were
   released in Dec 2011". It gives no year for the invention. The video's year matches
   the release date, not a stated invention date.
3. **Gregg was chasing a MySQL problem "burning about 40% more CPU than expected".** The
   MySQL part is **supported**: "working on a MySQL performance issue". The **40% figure
   is not in any author text read.** The ACM Queue/CACM article, which is the likely
   source, was refused (403).

   A web search engine's summary (a third-party account, not a read of the article)
   attributes the figure to that article in two incompatible framings. One is "CPU usage
   reduced by 40 percent" after a fix. The other is "consuming around 40% more CPU
   resources than expected". These are different claims, a saving after a fix versus an
   excess before it. The operator-supplied Queue article must settle which, if either, is
   right.
4. **"Wider bar = more time."** This is **different in emphasis.** Gregg defines width as
   frequency of presence in the sampled stacks: "the more often it was present in the
   stacks", and "Widths are proporKonal to presence in samples". He stresses that the
   x-axis "is not the passage of time". Width approximates time only for timed sampling
   of on-CPU stacks. The Python 3.15 docs for Tachyon do say "width proportional to time
   spent", but that describes that tool, not Gregg's definition.
5. **Dean at Stanford 2010, building on Norvig.** This is **partly unsupported.** The
   earliest Dean table read here is LADIS 2009 (slide 24), so the table predates the 2010
   Stanford talk. In the 2010 Stanford deck, the table was not found in the slides read.
   None of Dean's slides read credits Norvig. Norvig's page has a closely matching table
   (0.5 ns L1; 150 ms US–Europe round trip; identical 5, 7, 25, 100, 20,000 and 250,000
   values). But the page dates only to "2001—2014", so these sources do not establish
   which table came first.
6. **L1 cache about half a nanosecond.** **Supported**: LADIS 2009 "L1 cache reference
   0.5 ns"; Norvig "fetch from L1 cache memory 0.5 nanosec".
7. **CA to Netherlands round trip about 150 ms.** **Supported**: LADIS 2009 "Send packet
   CA->Netherlands->CA 150,000,000 ns". Norvig phrases it "US to Europe and back".
8. **"Around 300 million times slower."** **This phrasing is not in either source.** It is
   arithmetic on the table (150,000,000 ns ÷ 0.5 ns = 3 × 10⁸). The arithmetic is
   consistent, but the claim is the video's own.
9. **King 2019: check once at the edge and turn the data into a type that can only exist
   if valid.** This is **supported in substance, in King's own terms.** On the edge: "at
   the boundary of your system, before *any* of the data is acted upon". On the type:
   "makes illegal states unrepresentable" and "preserves (in the type system!) the
   knowledge". King also qualifies the edge advice ("as far as possible, but no
   further"), which the video's "check once at the edge" drops. King's verb is "parse",
   not "check"; the article's argument is that a bare check "throws it away".
