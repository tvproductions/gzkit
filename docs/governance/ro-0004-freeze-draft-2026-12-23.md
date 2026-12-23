<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# RO-0004: the freeze (draft, 2026-12-23)

**Draft for the operator. Nothing here is booked.** Two acts, in this order: a change order on `RP-0005-work-packages`, then the freeze of `RO-0004-catalog-verbs-after-entry`. Commencing the order is a third act and is not part of this.

## 1. The change order, before the freeze

**Why.** Three commits of the requirement drafts (`28e85bf0b`, `d0cb30f7c`, `4dd5d5e75`) and the one that wrote the requirements (`41c6d6523`) carry this package's `Task:` trailer, so the two documents they changed count as its work. Neither is in its footprint, so `gz wp order accept` would refuse the order. That is the agent's error: they belonged under another trailer. A commit's trailer cannot be taken back, so the paths are added.

- **Change:** "Add the two documents the package's commits changed outside its footprint: the replacement requirements' draft and the contract rewrite's draft (GHI #1455)."
- **Superseded:** "The footprint without them."
- **Paths:** `docs/governance/ro-0004-replacement-requirements-draft-2026-12-23.md`, `docs/governance/harbor-contract-rewrite-draft-2026-12-23.md`

The footprint goes from 74 paths to 76.

## 2. The freeze

**Baseline,** each at revision 1:

- `REQ-0023-catalog-resume-refuses-altered`
- `REQ-0024-catalog-edit-on-record`
- `REQ-0025-catalog-lock-on-binding`
- `REQ-0026-catalog-reopen-named`
- `REQ-0027-catalog-withdraw-undelivered`

**Review receipt:** `arb-step-specreview-e5655cff03fc4d62bdffbdae177f24a4`, the third review. All five passed with no blocking finding.

**Risk note:**

> Green could still be wrong in six places. (1) A stored record with no start on the ledger, written by hand or held in an adopter's store: no criterion plants it, so a test must, and the check must fail it. (2) A start copied from the current value: each cites the commit or approved text it was read from, and one that cannot is marked unverified. (3) The lock held by the verb and missed by the replay: one test per case of REQ-0025 criterion 6. (4) The reopen exit shown on hand-written rows: REQ-0026 criterion 7 runs through the verbs. (5) A package close, and the states released and validated, can be shown on fixture rows only, which is no evidence of the real path. (6) The new check reads the live catalog on its first run, and a start that does not match refuses every catalog writer: the live store is read before the check lands. The review's other notes are in docs/governance/ro-0004-replacement-requirements-draft-2026-12-23.md, Carried to the build.

**Declared control:** `validator:catalog`.

- `gz validate --catalog` is the safeguard this order restores: today it passes a hand edit. Declaring it means an independent inspector must see it fail without the repair and pass with it (the point `RO-0004-catalog-verbs-after-entry/red/validator:catalog`), and the order cannot be accepted until that is signed.
- **What it asks of the build.** The inspection takes one commit, and every production change in that commit must be caught by that commit's own tests. So the whole replay lands in one commit: the altered-record finding of `REQ-0023`, the last booked form of `REQ-0024` and the lock of `REQ-0025`. The order's procedure splits the replay over its first two steps; this would join them.
- **Not declared, and why.** The lock inside the edit verb and the check on the `reopen` exit are refusals inside commands, and neither is one of the five kinds a freeze can declare; the requirements' own tests and the closing review cover them. The `gz-catalog` and `gz-wp` skills change with the code, but a skill's inspection waits on a self-test RP-13 has not built, so declaring one would hold this order open until then.

**Alterations to approve:** none are planned on the package.

**Evidence:** "The independent nine-criteria review passed all five requirements on its third round (arb-step-specreview-e5655cff03fc4d62bdffbdae177f24a4). REQ-0024 to REQ-0027 were written as reviewed and supersede REQ-0019 to REQ-0022, which the order's purpose and procedure still name; this baseline governs." The operator's approving words are added when given.

## What the freeze does

- **It binds the five.** None can be edited or frozen elsewhere; a change to one is a new requirement that supersedes it.
- **It seals the footprint.** Paths can then be added by change order, never dropped.
- **It fences the work until the order commences.** A write to any `src/` file in the footprint is refused, for any purpose, until then.
- **It starts nothing.** Commencing is a separate act, with its own question: whether any safeguard is switched off during the work.

**Still to come.** Seven files do not exist yet and cannot be declared: three manpages, the verbs' module, `test_catalog_edit.py`, `test_catalog_reopen.py` and `test_catalog_withdraw.py`. A change order adds them once they exist, on the operator's words then.
