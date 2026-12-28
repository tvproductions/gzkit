---
name: gz-wp
persona: main-session
description: Use to create, attach issues to, move, change, add evidence to or record an issue close on a work package (RP-/WP-nnnn-<slug>) through gz wp.
category: governance-infrastructure
lifecycle_state: active
owner: gzkit-governance
last_reviewed: 2026-12-28
metadata:
  skill-version: "0.48.0"
model: sonnet
---

# gz-wp

Run a work package through its record, lifecycle and change ladder with `gz wp` (drydock RO-5, `docs/governance/harbor-ro5-work-packages.md`; RP-12's contractor kit).

## The record

A package is `work` (one outcome, named by its `OUT-` id or short form `OUT-nnnn`, never its code) or `repair` (GitHub issues, its lane stored); a held drydock package takes `--number`, 0 to 15 (§ 13.3).
Its record in `data/catalog/work_packages.json` holds the formal work package (its four
sections, each text or `NA`), its OQE, alterations and departures. Never edit it by hand (ruling 3):

```bash
uv run gz wp new --kind repair --slug <slug> --issue <n> --lane lite
uv run gz wp new --kind work --slug <slug> --outcome <OUT-id> [--alteration ID:replaced:<text>]
uv run gz wp attach <WP-id> --issue <n>
```

Attaching an issue labels it `repair` and comments the package id on it (ruling 7);
if `gh` fails, the verb exits 2 and writes nothing: fix `gh` and re-run. Every verb names
a package by id, short form or old name (`RO-9`, `WP-01`; none for a package minted now)
and an order by id, short form or retired `ORD-` id; the ledger books the stored id (§ 13.3).

## Objective quality evidence

The OQE is required from initiation (amendment 1). Record each receipt, commit or path as the work produces it, so the record stands without explanation:
`uv run gz wp evidence <WP-id> --oqe "<entry>"`. Entries are append-only.

## An issue's close

`ghi-close` records each fixed issue against its repair package (ruling 10):
`uv run gz wp resolve <WP-id> <n> --commit <fix-sha> --reviewer <reviewer>`.
The last issue's close never closes the package; it closes only through Gate 5.

## The lifecycle

One step at a time. A work package moves `initiated`, `frozen`, `commenced`, `accepted`, `closed`.
A repair package moves only `initiated` to `closed`: steps 2 to 5 are its orders' (below), and its
own freeze, commence, accept and acceptance refuse and name the order's verb (RP-12 ruling 44).

1. **Initiate on the operator's words.** Only the operator initiates a work
   package. Pass their words verbatim; never author them. A withdrawn outcome takes no package.
   `uv run gz wp initiate <WP-id> --operator-text "<their exact words>"`
2. **Freeze after the independent review.** A reviewer who did not write the baseline checks each
   REQ against the nine criteria; the operator approves every planned alteration.
   `uv run gz wp freeze <WP-id> --baseline REQ-nnnn-<slug>@<rev> --risk-note "<note>" --review-receipt <id> --approve-alteration <id> --evidence <id>`
3. **Commence** once every surface the package works has its tag hung:
   `uv run gz wp commence <WP-id> --evidence <what was checked>`. This crosses the
   airlock and books `airlock_in`.
   Commit its work under a `Task:` trailer starting with the lowercased package id,
   `TASK-wp-02-resume-#1185`, how the exit knows the commit; a defect fix keeps its own.
4. **Prove and review.** `uv run gz wp acceptance <WP-id> init --author <session>`, then
   `prove --spec <file>` and `review --receipt <run-id>` on the frozen REQs; spec, quality
   and adversarial reviews approve each proof, its round limit in the `wp-acceptance` manpage.
5. **Accept** at the package's own final inspection (C10, never a QAI `<order-id>/final`), no tag
   still hung, once `uv run gz wp acceptance <WP-id> status` reads ready:
   `uv run gz wp accept <WP-id> --evidence <inspection>`. This crosses the airlock
   outward. A package stopped by an exit is excused, and unless its acceptance
   reads ready it closes as `redirect`, `pause` or `terminate`.
6. **Close through Gate 5.** The attestor is the operator, never defaulted; account every
   alteration and name each departure still open. A repair package closes from `initiated`
   once an order is closed, every order is closed through Gate 5 and every tag they hung is
   cleared, with no `--decision` of its own, on the operator's words (rulings 30, 62, 76,
   79, 225); a subagent's call is refused (ruling 77). A work package takes no words:
   `uv run gz wp close <WP-id> --decision proceed --attestor g0 --residual-risk "<risk>" --account <alt-id> --evidence <id>`
   A repair package:
   `uv run gz wp close <WP-id> --attestor g0 --operator-text "<their exact words>" --residual-risk "<risk>" --account <alt-id> --evidence <id>`

## Withdrawing a legacy unit

`uv run gz wp withdraw-legacy <OBPI-id> --reason "<why, and where its REQs went>" --attestor g0`
withdraws a legacy OBPI for good on the operator's word (RO-8), as `gz obpi withdraw`
does; the attestor is human and never defaulted, and `--dry-run` shows the event first.

## The run

Once commenced, each dispatch is booked, and the runtime holds the fix-cycle bound:

1. `uv run gz wp dispatch <WP-id> --role Implementer --model <tier> --req REQ-nnnn-<slug>`,
   and the same for `SpecReviewer` and `QualityReviewer`; a repair package's run
   verbs name `--order <order-id>`, and an issue is never a subject (ruling 64). The
   bound counts against that frozen subject, across packages: its first dispatch
   is free, any review in the package arms it, and each later one is a fix cycle. A work package that
   cannot dispatch declares `--role SingleDriver --reason "<why>"`; a repair package
   cannot. The verb mints the dispatch's id and prints its `GZKIT-DISPATCH:` line:
   put that line in the dispatched agent's prompt, and name another project's root
   with `--root <dir>` when the dispatch is meant for one (RP-12 rulings 1 and 35).
   A stamped `gz` call from any other root exits 3 before it writes (ruling 36).
   Void a dispatch you will not spawn, or one handed to a harness with no hooks, from the
   main session: `uv run gz wp dispatch <WP-id> --void <D-id> --reason "<why>"` (rulings 40, 42).
2. **At the bound the dispatch refuses (exit 3).** Do not route around it: a further
   repair cycle does not exist. Escalate:
   `uv run gz wp block <WP-id> --trigger operator-decision --reason "<why>" --next-action "<decision>"`. The
   runtime writes the count; you may add a recommendation among the exits.
3. **The operator rules:**
   `uv run gz wp unblock <WP-id> --attestor g0 --operator-text "<their exact words>" --exit <exit>`.
   `reopen` and `departure` add `--req <REQ-id>`, the REQ at the bound, once their act is booked:
   a waiver by `gz wp change`; `gz catalog reopen`, or for a repair REQ `gz wp req new --supersedes`.

## The change ladder

Every change to a live package is one `gz wp change`; its rung decides who approves, the
operator on `--attestor g0 --operator-text "<their exact words>"` (rulings 221, 226):

| Rung | Approver | Must carry |
|------|----------|------------|
| `pen_and_ink` | coordinator, marked by the open MX session | `--superseded` |
| `change_order` | operator | `--superseded [--stop <booking>]`, `--work-stopped` (work stops when the need is found) |
| `attachment` | operator | added work inside the boundary, no new tag-outs |
| `supplement` | operator | `--supplement <WP-id>`; a test change by change order is one |
| `alteration` | operator | `--item <id>` (`--configuration-change` for a new one) |
| `departure` | operator | `--item <id> --form deviation\|waiver --duration temporary\|permanent [--clear-by] [--stop <booking>]` |

An order sits inside a package: the unit Gate 5 sits at (RP-12 O2). Write its record with
the next `RO-/WO-nnnn-<slug>`; its kind is its package's, which is initiated and not closed.
A work order opens and freezes only until RP-5 builds its run, its package staying `initiated`
and never freezing itself. An alias is unique within its package (rulings 43 to 49). The
verb books `order_transitioned` to `opened` on the operator's words first (ruling 52):

```bash
uv run gz wp order new <WP-id> --slug <slug> --purpose "<what it restores>" \
  --operator-text "<the operator's words>" [--alias O<n>]
```

A repair requirement is held on its open repair package and answers an issue the package carries;
write it with the next `REQ-nnnn-<slug>`, naming the slug (rulings 45, 48). A change to its
obligation is a new REQ carrying `--supersedes`, never an edit (ruling 31); a clarification is
`uv run gz catalog edit` (`gz-catalog`). A REQ with no start takes one from the commit that first
held it; one history cannot prove goes to the operator first, then `--unverified` (REQ-0024):

```bash
uv run gz wp req new <WP-id> --slug <slug> --statement "<what must hold again>" \
  --criterion "<state>|<outcome>|<evidence>" --kind BEHAVIOR --problem-report <n>
uv run gz wp req record-start <REQ-id> --commit <sha> [--unverified]
uv run gz wp req accept-start <REQ-id> --attestor g0 --operator-text "<the operator's words>"
```

Once its repair requirements are written, freeze the order on at least one of them, then
record commencement; the order moves one step at a time while its package is initiated
(rulings 2, 44, 61). The freeze seals the package's footprint, so a change order may then
only add a path (ruling 56), approves each planned alteration no earlier freeze approved
(ruling 63), and declares each control the order restores untagged, `<kind>:<name>` of
`validator`, `check`, `hook`, `skill` or `rule`, each owing a red-witness point (rulings
266, 268, 269); its baseline refusals are in `docs/user/manpages/wp-order-freeze.md`.
Commencement crosses the airlock (ruling 65); commit under the package's `Task:` (step 3):

```bash
uv run gz wp order freeze <order-id> --baseline REQ-nnnn-<slug>@<rev> --risk-note "<risk>" \
  --review-receipt <receipt> [--approve-alteration <id>] [--declare <kind>:<name>] \
  --evidence "<what justifies it>"
```

Before the order commences, issue a tag for each surface the repair isolates, the
coordinator's act from the main session while an MX session is open, on an opened or frozen
order. The surface is `<kind>:<name>`: `validator:` a scope in its flag's spelling, `check:`
a step lower case and hyphenated, `hook:` a registered script or pre-commit id, bare or as
`hook:settings:<script>` or `hook:pre-commit:<id>`, `path:` a repo path; one open tag per
surface (rulings 110 to 127). `gz wp tag show` reads the open log, `--all` every tag:

```bash
uv run gz wp tag issue <order-id> --slug <slug> --class <Danger|Caution> --surface <kind>:<name> \
  --position <off|advisory|recording> --hazard "<hazard>" --removal-procedure "<how>" \
  --source order-work --check-level <C|D>
uv run gz wp tag show [--all] [--json]
```

Once the order is frozen, book a `Repair` dispatch on it; its subagent hangs each tag, its
call stamped with the dispatch `--dispatch` names; a hung tag reads open until its clear
(RP-12 rulings 6, 120, 129 to 133):

```bash
uv run gz wp tag hang <TAG-id> --dispatch D-<id> [--json]
```

Each hung tag owes an (I) point at its hanging and clearing, a cleared `validator`, `check` or
`hook` tag and each declared control a red witness, which takes the `--pair-receipt` that
`gz arb pair --commit <sha> --point <point>` writes; the runtime alone mints the QAI dispatch, whose
brief you relay unaltered, imported with `gz wp acceptance <order-id> review --receipt <path>` on a
frozen order after `init`. An accepted inspection with no finding signs the point (rulings 14, 236, 242 to 248, 266, 268, 274):

```bash
uv run gz wp inspect <WP-id> --order <order-id> --point <point> --model <tier> [--pair-receipt <path>] [--json]
```

A refuted inspection's import books each finding as a blocking line and the order's
`inspector-deficiency` stop, admitting its rework, entries citing each line with `--discrepancy`
(on a frozen order the live Repair dispatch's, ruling 259); re-inspect the point, its accepted
review's `buy_back` naming that point's lines, entries, root cause and corrective action (262),
then `gz wp unblock <WP-id> --order <order-id> --answer buy-back --review <id>`, one buy-back per
point, the last resolving the stop (260). A re-inspection's typed `stop` escalates the deficiency
to the operator, whose one answer on their words, `pen-and-ink` (unclear procedure) or
`change-order` (scope change), hands it back for the buy-back, the lines still open (ruling 258).

Once every tag issued on the order is hung and each hanging point is signed, record
commencement from the main session; an order with no tag commences only on a stated
`--no-isolation`, and a stopped order owes neither (rulings 108, 117, 143, 144, 243):

```bash
uv run gz wp order commence <order-id> --evidence "<what justifies it>" [--no-isolation "<why>"]
```

Once the work is done, authorize each hung tag's clearance from the main session, the
hanging dispatch over: ended (its `SubagentStop` books it) or voided with `gz wp dispatch
<WP-id> --void D-<id> --reason "<why>"` after a kill (rulings 6, 7, 114, 115, 118, 138). A
`Restoration` dispatch's subagent, never one that claimed the hanging dispatch, clears each
naming the position found; found otherwise than hung, the order is blocked, the verb exits
3 and the tag stays hung: put the block to the operator (rulings 129, 137 to 140):

```bash
uv run gz wp tag authorize <TAG-id> [--json]
uv run gz wp tag clear <TAG-id> --dispatch D-<id> --position-found <off|advisory|recording|on> [--json]
```

Each act of maintenance on a commenced order is booked from the stamped call of the live
`Implementer`, `SingleDriver` or `Restoration` that did it; the landing commit names it in its
subject, `(ENT-nnnn-<slug>)`, and `show` reads one no commit names as not landed (rulings 8, 167 to 192):

```bash
uv run gz wp entry book --dispatch D-<id> --slug <slug> --description "<what was done>" --before "<m>" \
  --after "<m>" --witness "<command or receipt>" [--discrepancy <DSC-id>]... [--json]
uv run gz wp entry show [--json]
```

What the work leaves broken goes on the list of discrepancies, always on an order (rulings 9,
178): the coordinator's call names `--order`, a performer's stamped call records a find. Grade
`blocks-return-to-service`, or `due-by-event` with the event in text. The coordinator clears,
citing an entry, a cleared tag or the issue it was filed as; an inspector's line with no
deficiency standing, the operator alone on their words (261, 263); a blocking or recurring line
carries root cause and corrective action (rulings 172, 179 to 181):

```bash
uv run gz wp discrepancy record --order <order-id> --slug <slug> --grade <grade> --source <source> --description "<what is wrong>" [--due-by "<event>"] [--tag <TAG-id>]
uv run gz wp discrepancy clear <DSC-id> (--entry <ENT-id> | --tag <TAG-id> | --ghi <n> | --attestor g0 --operator-text "<words>") [--root-cause "<text>" --corrective-action "<text>"] [--recurs <cite>]
uv run gz wp discrepancy show [--all] [--json]
```

The order's run is the package's run with `--order`: dispatch only against a REQ the
order's freeze holds, while it is commenced (ruling 57); `Repair` and `Restoration` name no
REQ, arm no fix cycle, and no stopping exit holds them (rulings 109, 132, 135). A block is a
stop on one of nine triggers (the `gz wp block` manpage), its reach and resolver read from
it; a performer names its stamped `--dispatch <D-id>` in place of `--order` (rulings 206,
207). It holds its trigger's reach, the order, a `scope-change` the package, a tag discrepancy or surveillance hold the surface (rulings 11, 209, 210, 231), until its resolver's answer clears it or the operator's
`--lift` ends it, on their words alone (rulings 222, 223), an authorized remedy admitting its
own acts unless the order is stopped (rulings 13, 59, 215, 218, 219); a frozen order fences
its footprint until it commences (116), a blocked, accepted or stopped one the tree (58):

```bash
uv run gz wp dispatch <WP-id> --order <order-id> --role Implementer --model <tier> --req REQ-nnnn-<slug>
uv run gz wp dispatch <WP-id> --order <order-id> --role <Repair|Restoration> --model <tier>
uv run gz wp block <WP-id> --order <order-id> --trigger <trigger> --reason "<why>" --next-action "<decision>"
uv run gz wp unblock <WP-id> --order <order-id> --answer <answer> [<evidence>] [--attestor g0 --operator-text "<their exact words>"]
uv run gz wp unblock <WP-id> --order <order-id> --lift --attestor g0 --operator-text "<their exact words>"
```

A drydock order (`RTS-0001`) takes no spec or quality review of its own: one `adversarial` receipt closes it,
approving and covering every requirement in all three parts, its reviewer booked as one `SpecReviewer`
dispatch and run under `gz arb step --max-output-chars -1` (the `wp-acceptance` manpage). Acceptance runs on
the order, its obligations the order's frozen REQs and its proofs and reviews under its id; accept refuses
until it reads ready, every owed (I) point is signed (243; the final comes after, at Gate 5) and the package's
sealed footprint holds, the order and requirement stores aside (ruling 66), and a refusal names every blocker,
the footprint among them (ruling 88). A stopped order is excused, but whether it read ready is booked, the
fact its Gate 5 reads (rulings 60, 84); a tag the order hung and nobody cleared holds every order, stopped or
not (refusal 6, ruling 142). Accept crosses the airlock outward:

```bash
uv run gz wp acceptance <order-id> init --author <implementing session>
uv run gz wp acceptance <order-id> status
uv run gz wp order accept <order-id> --evidence "<what justifies it>"
```

Gate 5 at the order closes it on the operator's verbatim words, relayed, never authored,
from `accepted`, or from `opened` as a terminate. Each decision carries its own field: proceed
the residual risk, redirect an opened, unfrozen order of the same package, pause the revisit
condition, terminate nothing more; a subagent's call is refused (rulings 73 to 77). A proceed
is refused unless acceptance booked it ready (80, 84) or another proceed holds its REQs (82);
every decision but a pause waits on a signed `<order-id>/final`, the QAI's final (271, 273):

```bash
uv run gz wp order close <order-id> --decision proceed --attestor g0 --attestation-text "<the operator's words>" --residual-risk "<text>" --evidence "<what justifies it>"
```

Work outside the package's general scope is a new work package, never a change.
A departure from specification is recorded only where the work cannot meet its
own approved specification; a difference from the prior shape is not one.

## Read

`uv run gz wp order show <order-id>` prints an order's record, its package's kind, its state,
its baseline and the REQs a proceed holds (ruling 78); `uv run gz wp show <WP-id>` the record,
state and history; `uv run gz wp runs` what the ledger says every run in flight, a package's
or an order's, has reached, a frozen order holding a live dispatch among them (ruling 136);
`uv run gz validate --catalog` checks the store against RO-5's rulings.

## Common Rationalizations

| Thought | Reality |
|---------|---------|
| "I'll fix the JSON directly, it's one field" | The store is edited only through verbs (ruling 3); a hand edit skips the checks `gz validate --catalog` reads. |
| "The operator clearly wants this started" | Initiation carries the operator's words. Without them there is no initiation. |
| "This scope change is small, pen and ink will do" | Pen and ink is administrative. A change to scope, boundary or test is a change order, and work stops. |
| "The close can default the attestor" | Gate 5 is the operator's own act; `--attestor` is never defaulted. |
