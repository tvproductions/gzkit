---
name: gz-adr-create
persona: main-session
description: Use to write a classic ADR, one architecture decision, and put an edition to the operator for approval through gz adr.
category: adr-lifecycle
compatibility: Requires GovZero v6 framework; provides governance rules internally for portable use across repositories
metadata:
  skill-version: "6.13.0"
  govzero-framework-version: "v6"
  version-consistency-rule: "Skill major version tracks GovZero major. Minor increments for governance rule changes. Patch increments for tooling/template improvements."
  govzero-compliance-areas: "charter (gates 1-5), lifecycle (state machine), linkage (ADR/OBPI/GHI), foundation-nominal-allocation (next-free-integer)"
  govzero_layer: "Layer 3 - File Sync"
lifecycle_state: active
owner: gzkit-governance
last_reviewed: 2026-12-22
model: opus
---

# gz-adr-create

Write a classic ADR: one architecture decision, the catalog's peer, made Current only by the
operator's approval of an identified edition (requirements model § 13.1; the classic ADR rulings
of 2026-11-08, `docs/governance/harbor-classic-adr-change-order.md`). The operator, 2026-12-22:
*"We need to return to the true purpose of an ADR."*

> **Self-Escalation (opus-tier).** The dialogue with the operator stays in the main session: a
> subagent cannot ask the operator a question or hear the answer. Below opus-tier, a bounded
> drafting track may go to an `Agent` with `model="opus"`, its result a draft you verify.

## When

- A consequential choice about ownership, dependencies, interfaces, persistence, recovery, trust or
  deployment is about to be built in. Surface it as a decision first.
- A significant catalog REQ (an ASR, `significant: true`) has no deciding ADR yet:
  `gz validate --catalog` lists it as an advisory.

Not for routine work or a correction inside an accepted decision: cite that ADR instead. Not for
work: a decision carries no checklist, version or briefs; the work goes to a work package.

## Procedure

1. **Check what is already decided.** Run `uv run gz adr show <ADR-nnnn>` for any decision the
   choice may sit under. An accepted ADR that covers it is cited, never re-approved.
2. **Write the first edition.** `uv run gz adr new --title "<title>" --slug <slug>` writes
   `docs/design/decisions/ADR-nnnn-001-<slug>.md`, proposed, from the classic template.
3. **Draft the sections with the operator**, one question at a time: scope, context, credible
   alternatives, decision and rationale, consequences. Recover justification already on record
   before researching; never invent rationale, alternatives or a past approval. The forcing
   functions (pre-mortem, inversion and the rest) stress-test the alternatives.
4. **Commit the edition**, then put it to the operator. Approval is the operator's separate act on
   that edition, never approval of work, a plan or a release.
5. **Book the approval on the operator's words:** `uv run gz adr approve <ADR-nnnn> --edition 001
   --attestor g0 --operator-text "<their words, verbatim>"`. It refuses an uncommitted edition.
   If the frontmatter write fails after the booking, `uv run gz adr approve <ADR-nnnn> --resume`.
6. **Link the ASRs it decides.** Each significant REQ names it in `decided_by`;
   `uv run gz adr show <ADR-nnnn>` lists them.
7. **Later changes.** An editorial change keeps the choice: `uv run gz adr revise <ADR-nnnn>`
   writes the next edition, approved again only if the operator asks. A materially different
   choice is a new ADR. A decision that no longer applies is retired on the operator's words:
   `uv run gz adr retire <ADR-nnnn> --reason "<why>" --replaced-by <ADR-nnnn> --attestor g0
   --operator-text "<words>"`.

## Ends

The skill ends when the edition is approved, or when the operator declines and the draft stays
proposed. It books nothing but what the operator says, and never names an agent as attestor.

## Legacy: version-shaped ADRs

The version-shaped ADR (`ADR-x.y.z`, holding OBPI briefs) is frozen for new work; its procedure
is `references/legacy-version-shaped-adr.md`, for reading or repairing an existing record. Its
kinds are retired for new records (H8). What it holds of a legacy record, for reading one:

- **Its kind.** *"Foundation = without it, we wouldn't be doing the project."* The lens for
  edge cases: **ports point to invariance; adapters are features**
  (`docs/user/concepts/adr-taxonomy.md`;
  `docs/user/concepts/foundation-feature-invariance-test.md`).
- **Its evaluation.** A legacy ADR package is scored by `gz-adr-evaluate`.
  **Pool ADRs are exempt**: a pool entry has no package; its evaluation fell at promotion.
