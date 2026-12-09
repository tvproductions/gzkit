---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-09T05:47:04Z'
agent: claude-code
session_id: 794cf783-f407-4ab2-b80e-e80b51976294
continues_from: .gzkit/handoffs/20261209T005828Z-rp0002-one-home-terms-landed-glossary-line-rp12.md
---

## The Picture

### Tactical

Now: the MX lease is renewed for 24h on the operator's word; RP-0002's term-half witness stands landed (f5e6ad11d). Next, on the operator's go: who drains the 17 held definitions, then the minting.

### Operational

Did not move since 20261209T005828Z-rp0002-one-home-terms-landed-glossary-line-rp12.md: out of service since 2026-10-20 at the drydock level (49 days), 110 blocking of 116 open contract lines. Finding 5's order stands: the identifier kinds (RP-0002: the minting remains), then every unit minted, then RP-14's baseline.

### Strategic

Did not move: 1.0 is gzkit governing agent work through ruled records rather than prose, as 20261207T230853Z-rp0002-opened-identifier-module-landed-task2-next.md states.

## Current State Summary

Since 20261209T005828Z-rp0002-one-home-terms-landed-glossary-line-rp12.md, which landed in 73bfabd9d, one act: the MX session lease was renewed on the operator's word.

- gz mx renew --attestor g0 booked mx_session_lease_renewed for session 57346836-b4d2-414f-b5b1-04898f13456f at 2026-12-09T05:45:36Z, lease 24h. No guard ran; the marker stays and advisory debt keeps aging (1269h at this handoff).
- RP-0002's term half of the one-home witness stands as landed in f5e6ad11d: gz validate --one-home-terms in the per-change gz check, 17 definitions in 15 live files held by data/one_home_terms_baseline.json, the term-half line cleared and a new RP-12 line for the glossary's half.
- origin/main matched HEAD (0 0) before this handoff; this handoff and the renewal's ledger row are pushed by gz git-sync.

## Important Context

- The lease is renewed, not the work closed: gz mx exit through the gz-mx skill remains the full-strength gate, on the operator's words.
- The term-half witness reads § 13's vocabulary on every run; the agent exempted the whole requirements model as the home, an open point for the operator.
- The negative controls one-home-terms (26 members) and one-home-terms-baselined read the live model from the working directory, gzkit-tree controls like identifier-kinds.

## Decisions Made

- [operator-ruled] Renew the MX session's lease (verbatim: "renew mx lease").
- [operator-ruled] Write a fresh handoff and git-sync (verbatim: "handoff & git sync").
- [agent-chose] Renewed through the gz-mx skill with --attestor g0 and no other flag, as its § Workflow step 3 gives it.

## Immediate Next Steps

1. Present this handoff and book the operator's ruling with gz handoff decide.
2. Put to the operator who drains the 17 held definitions in data/one_home_terms_baseline.json (each linked to § 13, reworded, or moved into § 13 by ruling), and whether the requirements model's sections outside § 13 should be read rather than exempt.
3. RP-0002's remaining identifier line, on the operator's go: the minting (§ 13.3), after which the module's tests name RP-0002's FIXes with @covers.
4. GHI #1437, on the operator's go: pin both shared consoles' width in CliRunner during invoke, yielding to hostile_console, and move the ten COLUMNS-patching tests onto the runner.
5. The operator reviews the canaries owed, identifier-kinds and requirements-catalog-orders among them, and the new one-home-terms pair (gz canary review).

## Pending Work / Open Loops

- RP-0002's identifier line stays open: the minting and the module's tests naming RP-0002's FIXes.
- The 17 held definitions have no owning package beyond the baseline.
- RP-12's open line: the glossary's units-of-work entries held to § 13 when O8 builds data/glossary.json.
- Carried: help prose citing drydock packages and gz wp order new --alias retire at the minting; RP-0005's re-identification of WP-01-astral-toolchain; the hexagon-region tests standing as advisory findings; § 13.2's work package kind against the store's closed set and the number-0 canon point; the scheduled Dependency currency and full-strength-report CI jobs unexamined.
- The renewed lease runs 24h from 2026-12-09T05:45Z.

## Verification Checklist

- uv run gz handoff resume (position: 110 blocking, 116 open contract lines)
- uv run gz validate --one-home-terms (exit 0)
- the ledger's last mx_session_lease_renewed row names session 57346836-b4d2-414f-b5b1-04898f13456f
- git rev-list --left-right --count origin/main...HEAD (0 0 after git-sync)

## Evidence / Artifacts

- `.gzkit/ledger.jsonl`
- `.gzkit/handoffs/20261209T005828Z-rp0002-one-home-terms-landed-glossary-line-rp12.md`
- `src/gzkit/governance/trust_audits/one_home_terms.py`
- `data/one_home_terms_baseline.json`

## Shift Turnover

Composed from the ledger as it stood at 2026-12-09T05:47:04+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

3034 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
