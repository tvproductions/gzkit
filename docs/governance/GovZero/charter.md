# GovZero Charter v6

Status: Active
Last reviewed: 2027-01-02
Authority: Canon (sole authority for gate definitions)

This document is the **sole authority** for GovZero gate definitions and semantics.
All other documents MUST reference gates by number only and defer here for meaning.

Gate definitions are *procedures* in the Four P's stack. They trace upward to the
[GovZero command doctrine](command-doctrine.md) (philosophy layer, Article 10):
the doctrine governs *why* the gates exist; this charter remains the sole
authority for *what* the gates are.

---

## Authority Boundary

| Role | Authority |
|------|-----------|
| **Human** | Decides each order at Gate 5, in their own words; attests to a legacy ADR closeout |
| **Agent** | Assists with implementation, testing, documentation; presents artifacts |
| **Audit** | Runs post-attestation to reconcile artifacts; does not grant authority |

Human attestation is the closing gate. Agents cannot attest on behalf of humans.
Audit is a reconciliation mechanism, not an authority mechanism.

---

## Gate Definitions

**Five questions that every order answers** (operator, 2027-01-01: *"yes, keep all five gates as the five questions"*). An order is a work order or a repair order. The gates add no step: each points to evidence the order already has. [Moves and roles](../specifications/moves-and-roles.md#the-five-gates) says how the answers are shown, and what is built.

An order answers all five in both lanes. A small one answers briefly: *no change to the manual* is an answer, and an empty answer is not.

### Gate 1: Intent

**Question:** Did we agree what and why before starting?

**Evidence:** The order's goal, scope and requirements, reviewed and frozen.

---

### Gate 2: Tests

**Question:** Does the code do it?

**Evidence:** A passing proof for each requirement. Coverage stays at or above the floor (`thresholds.coverage_floor` in `.gzkit/manifest.json`).

---

### Gate 3: Documentation

**Question:** Does the manual say what it does?

**Evidence:** The closing review checks the manual against the work.

---

### Gate 4: Behavior

**Question:** Does it work the way a user meets it?

**Evidence:** The order's trials, and a passing scenario for anything a user meets.

---

### Gate 5: Human Attestation

**Question:** Does the operator accept it?

**What it closes:** An order: every work order, every repair order while out of service, and in normal service a repair order whose level is critical or catastrophic. The decision is proceed, continue, redirect, pause or terminate. Where there is something to run, the operator tries it first.

**Artifact:** The operator's own words, recorded on the ledger with the decision and a timestamp.

**Where it does not sit:** In normal service, a repair order whose level is negligible or marginal closes on an independent reviewer's confirmation, which is its fifth answer. A package closes by the operator's separate act, which is not Gate 5. An amendment is acknowledged, not attested. Return to service is the operator's own act.

**Legacy:** For records made before work orders, Gate 5 also names ADR closeout and OBPI completion, and it is universal there: every OBPI completion in every lane, kind and sensitivity needs the operator's attestation (ADR-0.0.36, GHI #342; `AGENTS.md` § Gate Covenant). It read "Heavy lane only (required for ADR closeout)" until 2026-10-10 (corrected under R&D run `renewing-vows`, row 2 (a)).

**Authority:** Human attestation is the sole authority for closing an order, and for a legacy ADR closeout.
Agents present artifacts; humans observe and attest. Audit runs post-attestation.

---

## Lane Doctrine

**For an order, the lane no longer picks the gates** (operator, 2027-01-01). It says whether something others rely on changes.

**Legacy:** For an ADR and its OBPIs, the lane still picks them, as below. There Gate 1 is the ADR document, Gate 2 passing unit tests, Gate 3 a clean documentation build with valid links, and Gate 4 passing Behave scenarios for CLI, API and schema contracts.

| Lane | Gates | Trigger |
|------|-------|---------|
| **Lite** | 1, 2, 5 | Internal-only implementation, documentation, process, or template changes that do not change an external runtime contract |
| **Heavy** | 1, 2, 3, 4, 5 | Changes to commands, APIs, schemas, or other runtime contracts used by humans or external systems |

Default lane is Lite. Escalate to Heavy only when a command, API, schema, or
runtime contract changes. Documentation-only, process-only, and template-only
changes remain Lite unless they also change one of those external surfaces.

---

## Closeout Attestation Terms

These are for a legacy ADR closeout. An order's decision uses Gate 5's five words.

Human attestation of an ADR closeout MUST use one of these exact forms:

| Term | Meaning |
|------|---------|
| **Completed** | ADR work finished; all claims verified |
| **Completed — Partial: [reason]** | Subset accepted; remainder deferred with rationale |
| **Dropped — [reason]** | ADR rejected; clear rationale provided |

These terms are canonical. Other terms (accept, approve, sign off) are not valid for closeout.

---

## References

- ADR lifecycle and status mapping: [adr-lifecycle.md](adr-lifecycle.md)
- ADR status table: [adr-status.md](adr-status.md)
- Closeout ceremony behavior: [audit-protocol.md](audit-protocol.md)
- ADR/OBPI/GHI/audit linkage: [adr-obpi-ghi-audit-linkage.md](adr-obpi-ghi-audit-linkage.md)
- Agent contract: [AGENTS.md](https://github.com/tvproductions/gzkit/blob/main/AGENTS.md)
- Machine-readable governance: [config/governance_manifest.json](https://github.com/tvproductions/gzkit/blob/main/config/governance_manifest.json)
