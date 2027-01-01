---
mode: CREATE
adr_id: null
branch: main
timestamp: '2027-01-01T15:37:43Z'
agent: claude-code
continues_from: .gzkit/handoffs/20270101T125215Z-taxonomy-specified-ro0008-awaits-return.md
---

## The Picture

### Tactical

The specification of the whole work taxonomy is committed as a draft and is being ruled on one question at a time. Next: a third independent check of its newest parts, then the remaining proposals. RO-0008 still waits for the operator to send it back to work.

### Operational

The operator put the specification ahead of everything else on 2027-01-01. Steps 4 to 7 of the contract can be built from it once its proposals are ruled. In the way: 110 proposed fields and several proposed rules, and RO-0008, whose accepted state holds the uncommitted code.

### Strategic

gzkit replaces the ADR and OBPI process with records an operator can read and decide on. The specification says what each record holds, which ISO/IEC/IEEE clause it answers, and whether it is ruled, built or only proposed, so that a ruling is done only when it works.

## Current State Summary

The draft grew from 33 records to 51 and is committed in d0f339a0c: seven pages on records, moves, standing rules and coverage, plus a JSON schema. It holds 516 fields: 328 built, 78 ruled and never built, 110 proposed.

An independent checker made two passes. The first found 73 certain faults, several against rulings in force. The second found 66 fixed, 7 partly fixed, and 9 more. All were then corrected. That last round, the items added because the operator asked about what was missing, and the day's rulings have not been checked independently.

Coverage of what the standards name, by this session's judgment: of 73 documents, 32 are met, 26 specified and not in use, 15 not needed; none is missing. Of 22 record kinds 14, 4 and 4; of 30 processes 17, 12 and 1.

The operator read the pages in a local browser copy and said they look strong. They have approved three parts, listed under decisions, and nothing else.

RO-0008 was not touched: it is accepted, and its fixes and the two new steps are still uncommitted.

## Important Context

- Specified does not mean approved or built. Only what is marked ruled is ruled.
- The pages are generated. Their source is artifacts/taxonomy-2027-01-01/generator (records.json, coverage.py, moves.md, rules.md, readme.md), which Git ignores, so it exists on this Mac only. Edit it, then run gen.py, check.py and read.py with uv run python from the repository root. check.py takes the folder of standards texts, which was /private/tmp/claude-501/s/667929629402/scratchpad/read and may be cleared; the PDFs are in the operator's iCloud IEEE folder.
- The standards are licensed and the repository is public: cite clauses, use our own words. A search for shared runs of seven words found clause titles only.
- IEEE 730-2026 and 1012-2024 restrict use with AI and are used nowhere. The operator has not ruled on them.
- The risk ruling changes requirements model line 350, and RSK, TRL and RET would be new rows in its table of id kinds. The model itself has not been amended.
- Two rulings conflict: the model's section 13.6 wants proof at the commit under review before an outcome is validated, and the ruling of 2026-12-29 says a proof ages only with its requirement. The draft follows the later one and says so.
- Three rulings were taken in this sitting. After five, stop and say what they add up to.
- gz git-sync refuses to stage everything while src or tests are changed. Stage by path and use --no-auto-add.

## Decisions Made

- [operator-ruled] The ISO/IEC/IEEE-based specification of the whole work taxonomy comes before everything else (verbatim: "the most important thing i've requested is an iso/ieee-standards based specification for all of the alm work taxonomy. all of it. nothing else is more important.").
- [operator-ruled] An emergency is declared only by the operator; the smallest change that stops the harm may go in first, and its repair order still owes the cause, trials, review and Gate 5 (verbatim: "I don't know how many emergencies we'll get, I'll go with what is recommended").
- [operator-ruled] Each risk has a record: what could go wrong and what it would do, its type, where it was found, and what answers it or the Gate 5 that accepted it, with no scores (verbatim: "yes, add the risk record in that form").
- [operator-ruled] Risks have four types, by what is harmed: the record, the user's work, a secret, the operator's authority; another is added only by a ruling (verbatim: "do this: I recommend starting with the four. Adding a type later takes only a ruling from you.").
- [operator-ruled] The draft is committed and synced, asked as publishing it to the public repository (verbatim: "we need a handoff and git sync").
- [agent-chose] record-contents.md stays uncommitted, because the specification replaces it and parts of it are wrong.
- [agent-chose] The specification is committed under the drydock's trailer, so that RP-0005's footprint does not hold RO-0008.

## Immediate Next Steps

1. Have an independent reader check what the last three rounds changed: standing rules, risk, measure, architecture description, the order's approach, stop, review, ledger correction and the rescored coverage page. Correct what it finds.
2. Go on putting the proposals to the operator, one question at a time and explained in full. First: whether a proof must be at the commit under review before an outcome is validated; whether suiting gzkit to a new system or Git version is a fix or new work; the new id kinds; whether IEEE 730 and 1012 may be used.
3. Ask the operator for the decision RO-0008 waits on: send it back to work for its three Git faults. Record it with gz wp order close, decision continue, in their own words. Never write those words.
4. Once it is back at work, commit the Git fixes under RP-0005 and the two new steps under RP-0012, separately, and take RO-0008 to its Gate 5.
5. Build steps 4 to 7 of the contract from the specification, as its parts are ruled.

## Pending Work / Open Loops

- The rulings on emergencies, risks and risk types are specified and not built.
- On approval: amend the requirements model where the draft changes it, and decide whether these pages join its section 13 or it points to them.
- Delete or replace docs/governance/record-contents.md once the operator agrees.
- The generator needs a home in the repository, or the pages become the source and are edited by hand.
- Licensing of IEEE 730 and 1012: unanswered.
- Still open from before: files outside RP-0005's footprint committed under its trailer, the old labels (contract line 3025), step 3's four commands, contract decisions 4 to 8, and that landed closes need Git 2.31 or newer.

## Verification Checklist

- uv run gz validate --documents --one-home-terms --canon-relative-links passes.
- uv run gz wp order show RO-0008-fingerprints-nothing-lost reads accepted.
- git status shows the src and tests changes still uncommitted. artifacts/taxonomy-2027-01-01/backup holds them in all-uncommitted-2.patch and untracked-2.tar.
- uv run -m unittest tests.commands.test_wp_order_continue tests.test_order_approved_fix passes, 15 tests.

## Evidence / Artifacts

- `docs/governance/specifications/README.md`
- `docs/governance/specifications/coverage.md`
- `docs/governance/specifications/standing-rules.md`
- `docs/governance/specifications/records.schema.json`
- `docs/governance/repair-order-specification.md`
- artifacts/taxonomy-2027-01-01/generator (on this Mac only)

## Shift Turnover

Composed from the ledger as it stood at 2027-01-01T15:37:43+00:00 ; an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- `RO-0008-fingerprints-nothing-lost` (RP-0005-work-packages) accepted

## Settled Rulings

3388 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
