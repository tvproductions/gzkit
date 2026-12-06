# Primary texts: four debugging techniques

Source record for the R&D run [`docs/rnd/eleven-techniques.md`](../../eleven-techniques.md).
It covers techniques 1 to 4 of the four given to this reader: the wolf fence algorithm, git bisect,
delta debugging and git's pickaxe. Read on 2026-12-06. This is a dated record: it states what each
primary text said on that date, quoted, and keeps what the texts say apart from what the video says
about them.

Quotations are short and attributed. Ellipses and bracketed notes are the reader's.

## The wolf fence algorithm

**Citation.** E. J. Gauss, "The 'Wolf Fence' Algorithm for Debugging", *Communications of the ACM*
25(11), November 1982, p. 780. DOI 10.1145/358690.358695.

**URLs tried, 2026-12-06.** Every primary host refused automated retrieval:

| URL | Returned |
|-----|----------|
| `https://dl.acm.org/doi/10.1145/358690.358695` | HTTP 403 Forbidden, no body |
| `https://dl.acm.org/doi/pdf/10.1145/358690.358695` | HTTP 403 Forbidden, no body |
| `https://cacm.acm.org/research/the-wolf-fence-algorithm-for-debugging/` | HTTP 403 Forbidden, no body |
| `https://cacm.acm.org/?p=12439` | HTTP 403 Forbidden, no body |
| `https://cacmb4.acm.org/magazines/1982/11/10749-the-wolf-fence-algorithm-for-debugging` | HTTP 403 Forbidden, no body |

A second attempt at the ACM hosts with a plain HTTP client was refused by this session's permission
check, so no further retrieval was made. No mirror was used. A web search turned up a scispace listing
and a Wikipedia-derived IPFS mirror. Both are secondary, and neither was read as a source here.

**Status: not obtained.** The text must come from the operator, for example as a PDF downloaded
through an ACM Digital Library login and placed beside this file.

No quotation is given, because none could be taken from the primary text. A search-engine summary
claimed that the abstract mentions a "Lions in South Africa" method. That summary is secondary and
unverified, and it is recorded here only so that the operator knows what to check once the text is in
hand.

## git bisect and `git bisect run`

**Citation.** git-bisect(1), *Git documentation*, git-scm.com.

**URL read.** <https://git-scm.com/docs/git-bisect>, 2026-12-06. The quotations were checked
word for word against the locally installed manual page (`man git-bisect`, git 2.54.0, Apple Git-157),
which matches the web page except for the one variant noted below.

**Status: read in part.** The DESCRIPTION, "Alternate terms" and "Bisect run" sections and the
progress-output examples were read. The other subcommands (skip, replay, visualize and so on) were
not read closely.

What bisect is:

> "This command uses a binary search algorithm to find which commit in your project's history
> introduced a bug. You use it by first telling it a "bad" commit that is known to contain the bug,
> and a "good" commit that is known to be before the bug was introduced. Then git bisect picks a
> commit between those two endpoints and asks you whether the selected commit is "good" or "bad". It
> continues narrowing down the range until it finds the exact commit that introduced the change."
> (git-bisect(1), DESCRIPTION)

Bisecting for any property, not only for bugs:

> "In fact, git bisect can be used to find the commit that changed **any** property of your project;
> e.g., the commit that fixed a bug, or the commit that caused a benchmark's performance to improve.
> To support this more general usage, the terms "old" and "new" can be used in place of "good" and
> "bad", or you can choose your own terms." (git-bisect(1), DESCRIPTION)

> "In this more general usage, you provide git bisect with a "new" commit that has some property and
> an "old" commit that doesn't have that property. Each time git bisect checks out a commit, you test
> if that commit has the property. If it does, mark the commit as "new"; otherwise, mark it as "old".
> When the bisection is done, git bisect will report which commit introduced the property."
> (git-bisect(1), "Alternate terms")

Step counts, as the documentation's worked examples show them:

> "Bisecting: 675 revisions left to test after this (roughly 10 steps)"

> "Bisecting: 337 revisions left to test after this (roughly 9 steps)"

The exit-code contract of `bisect run`:

> "Note that *<cmd>* run with *<arg>* should exit with code 0 if the current source code is good/old,
> and exit with a code between 1 and 127 (inclusive), except 125, if the current source code is
> bad/new." (git-bisect(1), "Bisect run", web page)

The installed 2.54.0 manual page words the start of this sentence differently ("Note that the script
(`my_script` in the above example) should exit with code 0 …"). The contract it states is the same.

> "Any other exit code will abort the bisect process. It should be noted that a program that terminates
> via exit(-1) leaves *$?* = 255, (see the exit(3) manual page), as the value is chopped with *& 0377*."

> "The special exit code 125 should be used when the current source code cannot be tested. If the
> script exits with this code, the current revision will be skipped (see git bisect skip above). 125
> was chosen as the highest sensible value to use for this purpose, because 126 and 127 are used by
> POSIX shells to signal specific error status …"

In short, from the text above: 0 means good/old; 1 to 127 except 125 means bad/new; 125 means skip;
any other code aborts the bisect.

## Delta debugging (ddmin)

**Citation.** Andreas Zeller and Ralf Hildebrandt, "Simplifying and Isolating Failure-Inducing
Input", *IEEE Transactions on Software Engineering* 28(2), February 2002, pp. 183–200.

**URL read.** <https://www.st.cs.uni-saarland.de/papers/tse2002/tse2002.pdf>, 2026-12-06. This
is an **author-hosted copy** on the Saarland software-engineering chair's site. The landing page
<https://www.st.cs.uni-saarland.de/papers/tse2002/> gives the venue as "IEEE Transactions on Software
Engineering 28(2), February 2002" and "pp. 183-200", and calls itself an archive: "Dies ist ein Archiv
des alten Softwaretechnik Lehrstuhls der Universität des Saarlandes … Es ist nicht länger aktuell."
The PDF runs 17 pages, numbered 1 to 17 under the running head "IEEE TRANSACTIONS ON SOFTWARE
ENGINEERING, VOL. 28, NO. 2, FEBRUARY 2002". Its pagination is not the journal's 183–200, so it may
not match the IEEE version of record page for page. The IEEE Xplore page
(`https://ieeexplore.ieee.org/document/988498`) returned an empty body to the fetch tool, so the
version of record was not compared.

**Status: obtained in full (author-hosted copy); read in part.** These parts were read: the
abstract, Section I, Sections II-A and II-B (Definitions 8 to 10 and the algorithm's rationale),
Figure 5 (the algorithm), Proposition 11, and Section IV-B (Mozilla). The mathematical notation on
pp. 4–5 was read from rendered page images, because text extraction garbles its symbols.

Abstract:

> "Given some test case, a program fails. Which circumstances of the test case are responsible for the
> particular failure? The Delta Debugging algorithm generalizes and simplifies some failing test case
> to a minimal test case that still produces the failure; it also isolates the difference between a
> passing and a failing test case." (p. 1)

> "In a case study, the Mozilla web browser crashed after 95 user actions. Our prototype
> implementation automatically simplified the input to 3 relevant user actions. Likewise, it
> simplified 896 lines of HTML to the single line that caused the failure. The case study required 139
> automated test runs, or 35 minutes on a 500 MHz PC." (p. 1, abstract)

What ddmin is for:

> "Our minimizing delta debugging algorithm ddmin is fed with a failing test case, which it simplifies
> by successive testing. It stops when a minimal test case is reached, where removing any single input
> entity would cause the failure to disappear." (p. 1)

> "dd is a generalization of ddmin." (p. 1, on isolating the difference between a failing and a
> passing test case)

1-minimality:

> "Formally, we define this property as n-minimality: removing any combination of up to n changes
> causes the failure to disappear. If c is |c|-minimal, then c is minimal in the sense of
> Definition 9. The approximation which interests us most is 1-minimality. A failing test case c
> composed of |c| changes would be 1-minimal if removing any single change would cause the failure to
> disappear." (p. 4)

> "Definition 10 (n-minimal test case) A test case c ⊆ c✘ is n-minimal if ∀c′ ⊂ c · |c| − |c′| ≤ n ⇒
> (test(c′) ≠ ✘) holds. Consequently, c is 1-minimal if ∀δᵢ ∈ c · test(c − {δᵢ}) ≠ ✘ holds."
> (p. 4; transcribed from the page image)

> "1-minimality is what we should be aiming at. However, given, say, a failure-inducing input of
> 100,000 lines, we cannot simply remove each individual line in order to minimize it." (p. 4)

The algorithm (Figure 5, "Minimizing Delta Debugging Algorithm", p. 5, transcribed from the page
image):

> "Let test and c✘ be given such that test(∅) = ✔ ∧ test(c✘) = ✘ hold. The goal is to find
> c′✘ = ddmin(c✘) such that c′✘ ⊆ c✘, test(c′✘) = ✘, and c′✘ is 1-minimal."
>
> ddmin(c✘) = ddmin₂(c✘, 2) where ddmin₂(c′✘, n) =
> ddmin₂(Δᵢ, 2) if ∃i ∈ {1,…,n} · test(Δᵢ) = ✘ ("reduce to subset");
> ddmin₂(∇ᵢ, max(n − 1, 2)) else if ∃i ∈ {1,…,n} · test(∇ᵢ) = ✘ ("reduce to complement");
> ddmin₂(c′✘, min(|c′✘|, 2n)) else if n < |c′✘| ("increase granularity");
> c′✘ otherwise ("done").
>
> "where ∇ᵢ = c′✘ − Δᵢ, c′✘ = Δ₁ ∪ Δ₂ ∪ ··· ∪ Δₙ, all Δᵢ are pairwise disjoint, and
> ∀Δᵢ · |Δᵢ| ≈ |c′✘|/n holds."

> "Proposition 11 (ddmin minimizes) For any c ⊆ c✘, ddmin(c) is 1-minimal in the sense of
> definition 10." (p. 6)

The Mozilla case study:

> "In July 1999, Bugzilla, the Mozilla bug database, listed more than 370 open bug reports—bug
> reports that were not even simplified. With this queue growing further, the Mozilla engineers
> "faced imminent doom" [2]." (p. 1)

> "The results of this run are shown in Figure 11. After 82 test runs (or 21 minutes), only 3 out of
> 95 user actions are left" (Section IV-B)

> "Out of the 711 X events, only 95 were in[teresting] …" (Section IV-B; the sentence breaks across
> columns in the extraction, so only its opening is quoted)

> "The original Search for bug page has a length of 39094 characters or 896 lines" (Section IV-B)

> "After 57 test runs, the ddmin algorithm minimizes the original 896 lines to a 1-line input"
> (Section IV-B)

> "In principle, this minimization procedure could easily be applied automatically on the 12,479 open
> bugs listed in the Bugzilla database —provided that the bug reports can be reproduced
> automatically." (Section IV-B)

From these figures, the 139 test runs in the abstract equal 82 (user actions) plus 57 (HTML lines).
The paper does not state this sum. It is the reader's arithmetic.

## git's pickaxe (`-S`, `-G`, `--pickaxe-regex`, `--pickaxe-all`)

**Citation.** git-log(1), *Git documentation*, git-scm.com. The diff options are shared with
git-diff.

**URL read.** <https://git-scm.com/docs/git-log>, 2026-12-06. The page is about 163,000
characters long and was read in two passes; the pickaxe entries fall in the second. The quotations
were checked word for word against the locally installed manual page (`man git-log`, git 2.54.0).

**Status: read in part.** The `-S`, `-G`, `--pickaxe-all`, `--pickaxe-regex` and `--find-object`
entries were read. The rest of the page was not read closely.

> "-S<string>: Look for differences that change the number of occurrences of the specified <string>
> (i.e. addition/deletion) in a file. Intended for the scripter's use."

> "It is useful when you're looking for an exact block of code (like a struct), and want to know the
> history of that block since it first came into being: use the feature iteratively to feed the
> interesting block in the preimage back into -S, and keep going until you get the very first version
> of the block."

> "Binary files are searched as well."

> "-G<regex>: Look for differences whose patch text contains added/removed lines that match <regex>."

How `-S` differs from `-G`, in the documentation's own example:

> "To illustrate the difference between -S<regex> --pickaxe-regex and -G<regex>, consider a commit
> with the following diff in the same file:
>
> `+    return frotz(nitfol, two->ptr, 1, 0);`
> `...`
> `-    hit = frotz(nitfol, mf2.ptr, 1, 0);`
>
> While `git log -G"frotz\(nitfol"` will show this commit, `git log -S"frotz\(nitfol" --pickaxe-regex`
> will not (because the number of occurrences of that string did not change)."

> "Unless --text is supplied patches of binary files without a textconv filter will be ignored."
> (under -G)

> "--pickaxe-all: When -S or -G finds a change, show all the changes in that changeset, not just the
> files that contain the change in <string>."

> "--pickaxe-regex: Treat the <string> given to -S as an extended POSIX regular expression to match."

> "--find-object=<object-id>: Look for differences that change the number of occurrences of the
> specified object. Similar to -S, just the argument is different in that it doesn't search for a
> specific string but for a specific object id."

The difference, in the documentation's terms: `-S` selects a commit when the **number of
occurrences** of the string in a file changes. `-G` selects a commit when the **patch text** has an
added or removed line matching the regex. A commit that removes one occurrence and adds another in
the same file is found by `-G` and missed by `-S`.

## What the video says that the source does not

Each claim below is checked against the texts quoted above. A claim marked supported is reported
only so that the list is complete.

1. **Gauss 1982 CACM, and the "Lions in South Africa" method taught since vacuum-tube days.** This
   could not be checked, because the primary text was not obtained (all ACM hosts returned 403). The
   citation itself (CACM 25(11), November 1982, p. 780) is not confirmed from the primary text either.
   A search-engine summary says the abstract mentions "Lions in South Africa". Nothing seen mentions
   vacuum tubes or how long Gauss taught the method. These remain unverified until the operator
   supplies the text.
2. **Bisect finds the commit in about nine steps over 500 commits.** The documentation does not say
   this. Its worked examples show "675 revisions left … (roughly 10 steps)" and "337 revisions left …
   (roughly 9 steps)". The video's figure agrees with binary search (log₂ 500 ≈ 9), but it is the
   video's arithmetic, not a statement in the documentation.
3. **The git docs say you can bisect for anything that changed.** Supported in substance. The
   documentation says "any property of your project", with "the commit that fixed a bug" and a
   benchmark improvement as its examples, and supplies the old/new terms for this use.
4. **Zeller and Hildebrandt: Mozilla had 370+ unsimplified reports.** Supported, with context the
   video leaves out: "In July 1999 … more than 370 open bug reports—bug reports that were not even
   simplified."
5. **A 95-action crash reduced to 3.** Supported: "After 82 test runs (or 21 minutes), only 3 out of
   95 user actions are left". The 95 were themselves filtered from 711 X events.
6. **An 896-line HTML page reduced to one line in 139 test runs, about 35 minutes.** **This differs
   from the source.** The paper reduces the 896 lines to one line in **57** test runs. The 139 runs
   and the 35 minutes (on "a 500 MHz PC") are the figures for the **whole case study**: the
   user-action run (82 runs, 21 minutes) and the HTML-line run (57 runs) together. The video attaches
   the total to the HTML reduction alone. A further reduction by characters (Figure 2, p. 1) reaches
   `<SELECT>`.
7. **Pickaxe shows every commit where text was added or removed, including deleted code.** **This is
   only partly supported.** `-S` does find deletions ("addition/deletion"), but it selects only commits
   that change the **number of occurrences** of the string. A commit that removes one occurrence and
   adds another in the same file is not shown by `-S`, as the documentation's frotz example
   demonstrates. "Every commit where text was added or removed" describes `-G` (added or removed lines
   matching a regex) better than `-S`. Also, by default only the files that contain the change are
   shown. `--pickaxe-all` is needed to see the whole changeset.
