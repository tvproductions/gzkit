# REPORT: AirlineOps Parity Scan

## Metadata

- Date: 2026-12-28 (America/Chicago)
- Scanner: Codex, main-session
- gzkit: `agents/gzkit` at `f23431db6`
- Canonical source: unresolved
- Overall parity status: **Unknown** (the scan stopped at root resolution)
- Scope: GovZero governance tools, rules, policies and proof surfaces
- Identity rule: `GovZero = AirlineOps - (AirlineOps product capabilities)`

## Executive Summary

**Blocked at root resolution.** Missing, Partial and Divergent counts are unknown across P0–P3. Criticality and release sequencing require a completed comparison.

## Canonical-Root Resolution Evidence

The scheduled project directory `/Users/jeff/Documents/Code/gzkit` was absent.
The local gzkit checkout was at `/Users/jeff/Documents/Code/agents/gzkit`.
The invocation supplied no override. From that checkout,
`test -d ../airlineops && echo "sibling present" || echo "sibling missing"`
printed `sibling missing`. Step 2 of the scan skill requires stopping here.
The checkout at `../../airlineops` would require an explicit override.

## Canonical Coverage Matrix

Coverage of skills, instructions, vendor controls, agent guidance and governance documents is unassessed.

## Behavior / Procedure Source Matrix

Source mapping stopped before canonical declarations could be read.

## Habit Parity Matrix

Orientation, tool control, accounting, validation, verification, presentation and human authority remain unassessed.

## GovZero Mining Inventory

See the [blocked mining inventory](REPORT-airlineops-govzero-mining-2026-12-28.md).

## Parity Intake Rubric Decisions

Candidate classification requires source evidence.

## NOT GovZero Exclusion Log

No exclusions evaluated.

## Findings

The missing sibling is a scan prerequisite failure. All parity classifications remain open.

## Proof Surface Check

User docs, manpages and the operator runbook await comparison. The root check stopped execution before
`uv run gz cli audit`, `uv run gz check-config-paths`, `uv run gz adr audit-check ADR-<target>`
and `uv run mkdocs build --strict`.

## Next Actions

1. Point the scheduled project at the current gzkit checkout and supply the AirlineOps root explicitly.
2. Rerun from root resolution and replace both blocked reports. Assign ADR and OBPI follow-up from verified findings.

## Deferrals

The entire comparison awaits a resolved root. Revisit before the next scheduled scan on 2027-01-04.
