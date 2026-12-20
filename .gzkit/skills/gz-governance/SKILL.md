---
name: gz-governance
description: Namespace router → ADR/OBPI/ledger governance skills. Use to pick the governance intent before invoking the matched skill directly.
category: agent-operations
lifecycle_state: active
disable-model-invocation: true
owner: gzkit-governance
last_reviewed: 2026-12-20
metadata:
  skill-version: "0.9.2"
model: haiku
---

# gz-governance

| Intent | Skill |
|---|---|
| adr create | `gz-adr-create` |
| adr promote | `gz-adr-promote` |
| adr audit | `gz-adr-audit` |
| adr evaluate | `gz-adr-evaluate` |
| adr status | `gz-adr-status` |
| adr sync | `gz-adr-sync` |
| adr closeout | `gz-adr-closeout-ceremony` |
| obpi specify | `gz-obpi-specify` |
| obpi sync | `gz-obpi-sync` |
| obpi brief-drift | `gz-obpi-brief-drift` |
| obpi lock | `gz-obpi-lock` |
| semver migrate | `gz-migrate-semver` |
| ledger receipt | `gz-adr-emit-receipt` |
| validate | `gz-validate` |
| ontology | `gz-ontology` |
| health audit | `gz-health-audit` |
| intent trace | `gz-intent-trace` |
| [work package](../../../docs/governance/ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14) | `gz-wp` |
| catalog capability (operator-invoked) | `gz-catalog` |

Invoke the matched skill directly. See `gz-how` for the flows and the full catalog.
