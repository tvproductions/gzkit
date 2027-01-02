<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# What it stands on

**Status: every part is ruled, 2027-01-01, and it is not yet in force.** The other pages say what each record holds. This one says what the whole rests on, so that no page is read without it. Most of it was decided in 2026 and missing here until 2027-01-01; see the [waiting list](waiting-list.md).

## The charter

*"GZKit is the comprehensive realization of GovZero ALM, responsible for administering the development covenant, coordinating the engineering lifecycle, preserving authoritative project state, enforcing adopted governance obligations, and supporting human judgment over the conduct and completion of engineering work."* (adopted by the operator, 2026-12-22)

It administers seven things: the catalog, work, repair, release, governance, assurance and continuity. Its ledger, gates and attestation stay local, and nothing is split out of it now.

## The doctrine above this specification

The [command doctrine](../GovZero/command-doctrine.md) is gzkit's constitution: seven lines of command and ten articles (operator, 2026-10-10: *"ratify Part 0"*; *"it stands, add the seventh"*). Where a page here disagrees with it, the page is wrong. What it asks of these records:

| The doctrine | Where it lands here |
|---|---|
| One human commands, and signs (line 1, article 1) | [roles](moves-and-roles.md#roles); [Gate 5](control.md#gate-5-decision) |
| Every obligation has a position, and every position leaves a record (line 3) | [position](control.md#position); each record's *Approved by* |
| The commander is bound by doctrine until changing it on the record (line 4) | [the operator's duties](moves-and-roles.md#the-operators-duties) |
| Work is judged by someone who did not do it (line 6) | [independence](moves-and-roles.md#roles) |
| The last release's orders bind construction (line 7) | [gzkit builds gzkit](#gzkit-is-built-with-a-released-gzkit) |
| Work outside the scope is reported before any gate (article 4) | `matches_record` on the [final inspection](control.md#final-inspection) |
| The record names the model that did the work, and a swap needs prior leave (article 5) | `model` and `effort` on the [dispatch](control.md#dispatch); `fallback` on the [review](control.md#review) |
| One run is no bigger than one sign-off can honestly cover (article 6) | not settled for orders; on the [waiting list](waiting-list.md) |
| Evidence is artifacts, not an agent's account (article 7) | `shown` on [Gate 5](control.md#gate-5-decision); [receipt](control.md#receipt) |
| The operator keeps their own skills with planned unaided work (article 9) | the doctrine itself; no record here |
| Every check traces to an article, or retires (article 10) | `purpose` on the [control list entry](control.md#control-list-entry) |

## Keep what worked

*"this is a loosening/renaming of the old systems, not abandonment or greenfield"* (operator, 2026-10-30). The OBPI *"was NOT failing, at all actually"*. What failed was placing it in ADRs and tying a release to the ADR.

- **The OBPI pipeline comes first among what worked** (operator, 2027-01-01: *"Easily the most effective and valuable part of gzkit prior to the dry dock was the OBPI pipeline."*). It is [replicated in full for work orders](moves-and-roles.md#the-work-order-pipeline).
- A working part of the old process carries over by itself. Dropping one takes the operator's word.
- **If these pages are silent about something the old process did, that is a gap to report.** It is not permission to drop it.

## The goal is in two parts

*"that's a two-part: structure/system and migration to it."* (operator, 2026-12-18)

1. The structure is built and proven. Return to service ends this part.
2. The old workflows are fitted to it.

Then the operator decides what remains.

## gzkit is built with a released gzkit

*"build gzkit with gzkit, but with a released gzkit"* (operator, 2026-10-10). A changed rule or check governs the building of gzkit only once it has been released. Until then it is product, and it is proven on another project first. The drydock is the exception, under its own contract. Not built.

## Parts are built to be serviced

*"the parts we build are going to need their own mx awareness moving forward"* (operator, 2026-11-03). Each part is designed with its own self-test, alarms and off switch, and says which are off. An outcome's specification says so in `servicing`, and an order lists the parts it touches in `touches`, so that its direct effects can be tested. Each check level has a standard list of what it switches off. Those lists wait on a study of their own, which the operator commissioned and which has not opened.

## Whose files are whose

In a project that adopts gzkit, its commands, skills, rules, hooks and copies belong to gzkit. An upgrade replaces them, and edits to them are lost: *"Even if they do, the next update will overwrite everything"* (operator, 2026-09-27). The project's own records belong to the project, and an upgrade never touches them. Nobody edits either by hand. The person who signs is named in the project's own settings; in this project that is `g0`.

## One agent tool first

gzkit is made right under Claude Code first, and support for other agent tools is brought back after (operator, 2026-12-22: *"we are better off just perfecting gzkit under Claude Code and THEN backporting support for others."*).
