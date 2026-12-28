"""Per-claim ``exempts`` declarations for the qc negative-control claims (GHI #797).

Split out of ``_qc_negative_controls`` when the drain pass pushed that module over
the ``radon_raw_nloc`` block band. The split is by COHESION, not to go green: a
claim's registration (fixture + production entrypoint) and the judgment about
whether its gate has an exemption surface are different questions with different
evidence. The registration table is mechanical — it wires a control to a gate. This
map is an authoring judgment about what a gate *admits*, and it carries the bar
that judgment was made against. Grandfathering the oversize module instead would
have been the laundering ADR-0.0.73 Boundary Invariant #8 forbids, which is the
same doctrine this map exists to serve.

**The bar.** A claim is declared ``EXEMPTS_NONE`` only when no input makes its gate
ADMIT an item it has judged in violation. These are exemptions:

* a waiver / grandfather table (``data/*_waivers.json``, ``data/*_grandfather*.json``)
* an ``excluded`` / allowlist entry
* an escape marker or skip token in the scanned content
* an opt-in arm that is off by default, or an opt-out config that disables the check
* an authorization booking (the ``handoff-resume-*`` shape)

These are NOT: scope predicates (which artifacts the gate examines), threshold
parameters (a budget defines what a violation *is*), artifact-absent returns
(nothing to compare), and error-path returns.

**The severity line, sharpened by the Tier-B pass (2026-08-14).** Eight of the
seventeen gates read in that pass turned on a distinction the five bullets above
do not settle on their own: a gate that FINDS something and does not exit
non-zero on it. The line that separates the two cases is WHO CONTROLS THE
ADMISSION.

* A finding the gate classifies as advisory/non-blocking by a **fixed code
  property** — a separate finding type, a ``required: False`` in an in-code check
  table, a question that declares no validator — is OUTSIDE the judged set. The
  gate never claimed to enforce it, so there is nothing to admit.
* A finding the gate WOULD fail on, admitted by a **project-controllable input**
  — a flag whose default is off, a manifest entry, a config value, a data file,
  a marker, a ledger booking — is an exemption, however well justified.

That line is what separates ``readiness-audit`` (in-code ``required`` bits plus a
score threshold, declared ``'none'`` below) from ``skill-audit`` (identical
blocking/non-blocking split, but gated on ``--strict``, which is off by default —
disclosed, control owed). Justification is irrelevant to membership: the
``enforcement-floor`` exclusion is deliberate and ADR-backed and is STILL an
exemption, because the disclosed list is an inventory, not an accusation.

**Membership is a reading, never a scan.** Two heuristics have already failed this
exact question — a naming-convention scan over ``source_file`` matched 0 of 70, and
correlating claim ids against module stems matched 7 of 71 (see
``_derive_gate_targets``). A wrong entry here is worse than an absent one: it
launders an unexercised admit path into "nothing is owed". A gate WITH an exemption
is deliberately absent and stays on the disclosed list in
``data/exemption_control_grandfather.json`` until a control exercises its admit path.

Per-claim admit paths already located, and the claims not yet reached, are recorded
in ``docs/governance/exemption-control-triage.md`` so the next drain pass starts
from a reading rather than re-deriving one.
"""

from gzkit.enforcement import EXEMPTS_NONE

#: ``{claim_id: exempts}`` for every claim whose gate was read end-to-end and found
#: to carry no admit path. Consumed by ``register_qc_negative_controls``; a claim
#: absent from this map registers with ``exempts=None`` (UNDECLARED) and is
#: disclosed by ``gz validate --exemption-controls``.
QC_CLAIM_EXEMPTS: dict[str, str] = {
    # Diffs on-disk ADR canon against the derived index; every drift entry is a
    # finding and nothing suppresses one.
    "adr-status-freshness": EXEMPTS_NONE,
    # Char budget per file. Project-overridable, but a threshold defines what a
    # violation IS — it never admits one it has found.
    "instructions-files-budget": EXEMPTS_NONE,
    # Byte-compares rendition playback against committed AGENTS.md. The only
    # non-finding return is "no committed rendition exists" — nothing to compare.
    "invariant-coherence": EXEMPTS_NONE,
    "corpus-retirement-witness": EXEMPTS_NONE,
    # Scans governance prose for cited `src/gzkit/` modules. Its skip marker is an
    # escape token in the scanned content — an exemption by the bar above, however
    # well justified — so the admit path is exercised by a registered control
    # rather than declared away (GHI #1083).
    "doc-code-citations": "doc-code-citations-exempted",
    # The admit half itself reads the same gate through one membership test and
    # admits nothing of its own.
    "doc-code-citations-exempted": EXEMPTS_NONE,
    # AST-scans producers for payload keys neither ledger contract declares. No
    # waiver table, allowlist, escape marker or opt-in flag: every undeclared key
    # it finds is a finding. Its static-analysis scope (literal keys only) limits
    # what it CAN see and is disclosed in the audit docstring — a scope predicate,
    # not an exemption, and the committed-row parity fence covers the other side.
    "producer-field-parity": EXEMPTS_NONE,
    # Scans wheel-shipped Markdown for environment-rooted path literals. Nothing
    # project-controllable admits a literal it has judged in violation: there is no
    # waiver table, allowlist, escape marker or opt-in flag. The roots it does NOT
    # flag (~/, $HOME/, /tmp, /usr, /var, /private) are a fixed code property that
    # defines what a violation IS -- the threshold case the bar above excludes --
    # and the .md-only walk is a scope predicate, also excluded. GHI #900.
    "wheel-path-literals": EXEMPTS_NONE,
    # Scans rule, skill and agent canon for versioned Claude model IDs. No waiver
    # table, allowlist or marker admits one; the roots it reads and the ID pattern
    # are fixed code properties that define what a violation is. GHI #1284.
    "model-class-only": EXEMPTS_NONE,
    # Scans the live surfaces for a size limit stated as a number. No waiver table,
    # allowlist or marker admits one: the roots, the dated-record skips, the patterns
    # and the anchored history forms are fixed code properties that define what a
    # violation is, and the authority file is the scope's subject. GHI #1370, #1367.
    "size-limit-citations": EXEMPTS_NONE,
    # A prose fence: no waiver table, allowlist or marker admits a finding; the roots,
    # the patterns and the dated-record exclusions are fixed code properties that
    # define what a violation is (GHI #1379, GHI #1370).
    "canon-relative-links": EXEMPTS_NONE,
    # No waiver admits a disagreeing cell: the page's table and the ledger define it
    # (RP-12 ruling 275).
    "mode-contract-accepted": EXEMPTS_NONE,
    # No waiver, grandfather or cutover admits an omission: every handoff under
    # .gzkit/handoffs/ is replayed whatever its date. Archiving one moves it out of the
    # scanned directory (a scope predicate) and a void corrects the ledger the replay
    # reads, so neither admits a judged omission (RP-12 rulings 291 and 295).
    "handoff-turnover-replay": EXEMPTS_NONE,
    # The inventory is the tracking, not a waiver: an off item it lists is still
    # refused once on, and nothing admits an untracked one (GHI #1332).
    "astral-discipline-ty-strictness": EXEMPTS_NONE,
    # A prose fence: no waiver table, allowlist or marker admits a finding; the roots,
    # the patterns and the dated-record exclusions are fixed code properties that
    # define what a violation is (GHI #1381, GHI #1370).
    "related-skill-citations": EXEMPTS_NONE,
    # A prose fence: no waiver table, allowlist or marker admits a finding; the roots,
    # the patterns and the dated-record exclusions are fixed code properties that
    # define what a violation is (GHI #1360, GHI #1370).
    "harness-session-single-source": EXEMPTS_NONE,
    # A prose fence: no waiver table, allowlist or marker admits a finding; the roots,
    # the patterns and the dated-record exclusions are fixed code properties that
    # define what a violation is (GHI #1376, GHI #1370).
    "campaign-credit-citations": EXEMPTS_NONE,
    # A prose fence: no waiver table, allowlist or marker admits a finding; the roots,
    # the patterns and the dated-record exclusions are fixed code properties that
    # define what a violation is (GHI #1375, GHI #1370).
    "agents-md-numbering-citations": EXEMPTS_NONE,
    # A prose fence: no waiver table, allowlist or marker admits a finding; the roots,
    # the patterns and the dated-record exclusions are fixed code properties that
    # define what a violation is (GHI #1374, GHI #1370).
    "moved-fact-citations": EXEMPTS_NONE,
    # A prose fence: no waiver table, allowlist or marker admits a finding; the roots,
    # the patterns and the dated-record exclusions are fixed code properties that
    # define what a violation is (GHI #1373, GHI #1370).
    "tidy-verdict-citations": EXEMPTS_NONE,
    # A prose fence: no waiver table, allowlist or marker admits a finding; the roots,
    # the patterns and the dated-record exclusions are fixed code properties that
    # define what a violation is (GHI #1368, GHI #1370).
    "dependency-currency-citations": EXEMPTS_NONE,
    # Measures live briefs against packaged bounds. A project may record a ceiling
    # for a brief already over a bound, which is an admit path a project controls,
    # so it is exercised by a registered control rather than declared away. The
    # terminal-status skip is a scope predicate, as on `brief-structure`. GHI #1196.
    "brief-size": "brief-size-grandfathered",
    # The admit half reads the same gate and admits nothing of its own.
    "brief-size-grandfathered": EXEMPTS_NONE,
    # Checks the package against the hexagon's dependency rules. Its shrink-only
    # baseline, data/hexagon_dependency_baseline.json, is a data file a project
    # controls that admits a judged finding, so the admit path is exercised by a
    # registered control rather than declared away. A project with no package map
    # has nothing to compare, an artifact-absent return. RP-15 tranche 6.
    "hexagon-dependencies": "hexagon-dependencies-baselined",
    # The admit half reads the same gate and admits nothing of its own.
    "hexagon-dependencies-baselined": EXEMPTS_NONE,
    # Holds hexagon tests to fakes only, labels and @covers. Its shrink-only
    # baseline, data/hexagon_test_baseline.json, and the fake-adapter marker each
    # admit a judged finding, so the admit path is exercised by a registered control
    # rather than declared away. A project with no package map has nothing to
    # check, an artifact-absent return. RP-7, change order of 2026-11-12.
    "hexagon-tests": "hexagon-tests-baselined",
    # The admit half reads the same gate and admits nothing of its own.
    "hexagon-tests-baselined": EXEMPTS_NONE,
    # Validates data/catalog/ against its schemas and structure. No waiver table,
    # allowlist, baseline or flag admits a finding; the three files are the whole
    # subject, a scope predicate. Drydock RO-3.
    "requirements-catalog": EXEMPTS_NONE,
    # Tranche 3's edge, coverage and BDD checks read the same files with the PRD,
    # the manifest's gates, the ledger, features and tests; none admits a finding.
    "requirements-catalog-edges": EXEMPTS_NONE,
    "requirements-catalog-coverage": EXEMPTS_NONE,
    "requirements-catalog-bdd": EXEMPTS_NONE,
    # Tranche 4's forward rule reads the registry's types after its cutover; the
    # cutover bounds what is read, and nothing admits a finding.
    "requirements-catalog-forward-rule": EXEMPTS_NONE,
    # RO-5 tranche 1's work-package store checks; no table or flag admits a finding.
    "requirements-catalog-work-packages": EXEMPTS_NONE,
    # RP-12 O2's order store checks; no table or flag admits a finding.
    "requirements-catalog-orders": EXEMPTS_NONE,
    # RP-11's parent-field checks (W3, ruling 7); no table or flag admits a finding.
    "requirements-catalog-parentage": EXEMPTS_NONE,
    # RP-11's outcome record (§ 13.6; rulings of 2026-12-17 and -18); no table or flag admits one.
    "requirements-catalog-outcome-identity": EXEMPTS_NONE,
    "requirements-catalog-outcome-sources": EXEMPTS_NONE,
    # REQ-0024's replay of each record's last booked form; an unverified start is still held
    # to its form, and no table or flag admits a finding.
    "requirements-catalog-booked-form": EXEMPTS_NONE,
    # REQ-0025's replay of the lock over each booked edit; no table or flag admits a finding.
    "requirements-catalog-lock": EXEMPTS_NONE,
    # RP-12 O2's repair-requirement checks; no table or flag admits a finding.
    "requirements-catalog-repair-reqs": EXEMPTS_NONE,
    # Runs the MX hangar's hardening guards over the ledger's open sessions. No
    # waiver table, allowlist or flag admits a finding; in-hangar advisory comes
    # from the shared checkpoint every guard passes through, not from this gate,
    # and a session past its lease announces by its guard's level. GHI #1257.
    "mx-hardening": EXEMPTS_NONE,
    # The baseline `data/id_seam_baseline.json` admits each site it holds: a
    # project-controlled data file, so an exemption exercised by a registered
    # admit-half control rather than declared away. It is a shrink-ratchet in the
    # waiver-ratchet registry. Drydock RO-2.
    "identity-seam": "identity-seam-baselined",
    # No input makes the gate admit a drift between § 13.2 and the module: a row the
    # model or the classes change alone always fails (RP-0002).
    "identifier-kinds": EXEMPTS_NONE,
    # The shrink-only baseline admits each definition it holds; the admit half proves the
    # admission rather than declaring it away (RP-0002).
    "one-home-terms": "one-home-terms-baselined",
    # The admit half reads the same gate and admits nothing of its own.
    "one-home-terms-baselined": EXEMPTS_NONE,
    # The admit half reads the same gate and admits nothing of its own.
    "identity-seam-baselined": EXEMPTS_NONE,
    # The baseline `data/astral_discipline_baseline.json` admits each violation it
    # holds, and the exception register `data/astral_exceptions.json` admits each
    # non-Astral tool it names with a reason: project-controlled data files, so the
    # baseline is exercised by a registered admit-half control. Drydock RO-9.
    "astral-discipline": "astral-discipline-baselined",
    # The admit half reads the same gate and admits nothing of its own.
    "astral-discipline-baselined": EXEMPTS_NONE,
    # The deferred-annotations rule is one rule of the same gate, admitted by the same
    # baseline (scorecard row 23b).
    "astral-discipline-deferred-annotations": "astral-discipline-baselined",
    # The ceiling is a threshold parameter read from `[tool.ruff.lint.mccabe]`, and an
    # undeclared one is refused rather than admitted. A body of `...` alone is a scope
    # predicate fixed in code (it carries no decision), never a project-set input.
    # No waiver, marker or flag admits a function over the ceiling. RO-9 tranche 4.
    "complexity-ceiling": EXEMPTS_NONE,
    # AST scan of tests/** for a literal `git` argv spawned without the boundary
    # env. No waiver table, allowlist, escape marker or opt-in flag admits an
    # offender; the literal-argv scope is a scope predicate, disclosed in the
    # module docstring, not an exemption. GHI #977.
    "git-fixture-isolation": EXEMPTS_NONE,
    # Reads each registered chore's criteria and CHORE.md command spans for a shell
    # interpreter, an exit-forcing flag or a suppression writer. No waiver table,
    # allowlist or marker admits an offender. Registration is a scope predicate: an
    # unregistered chore is never run by `gz chores run`, so it discharges nothing.
    # GHI #999.
    "chore-suppression": EXEMPTS_NONE,
    # Requires a substantive `## Why foundation tier?` on every foundation ADR.
    # The sidecar filter selects WHICH files are ADRs; it admits no failing ADR.
    "kind-invariance": EXEMPTS_NONE,
    # Two arms, both fail-closed: `.gitattributes` must carry the LF directive,
    # and no tracked text surface may be committed CRLF. No per-file waiver.
    "line-endings": EXEMPTS_NONE,
    # Asserts the SessionStart orientation hook stays wired in both harnesses.
    # Every arm yields a finding; a missing script is an error, not a pass.
    "orientation-freshness": EXEMPTS_NONE,
    # Per-surface mechanism arms of the ratchet. The umbrella `waiver-ratchet`
    # claim and its silent-bypass arm DO carry an exemption (the registry's
    # `excluded` list), which is why only these two appear here — `excluded` is
    # consulted solely by the unregistered-file scan, never by these checks.
    "waiver-ratchet-closed-set-lock": EXEMPTS_NONE,
    "waiver-ratchet-dated-cutover": EXEMPTS_NONE,
    # Companion gate to `waiver-ratchet` (GHI #929). Unlike that umbrella claim it
    # carries NO exemption surface at all: `data/config_registry.json` has no
    # `excluded` list, so every top-level `data/*.json` must be owned by it or by
    # the waiver registry. The two are exhaustive by construction, and an escape
    # hatch here would reopen exactly the unowned-config hole the gate closes.
    "config-registry": EXEMPTS_NONE,
    # --- Tier-B pass, 2026-08-14 (GHI #797) --------------------------------
    # Criteria (a)-(d) over the AGENTS.md template and rendered file. Table rows
    # and fenced blocks are excluded from paragraph counting because neither IS a
    # paragraph (scope), and the budget overlay is a threshold. The prohibited-title
    # match is case-insensitive precisely so authoring case is not an escape. The
    # `_advisory` finding type is a SEPARATE heuristic ADR-0.0.54 reserves from hard
    # rejection, not a downgrade of criteria a/b/c/d.
    "agents-md-map-conformance": EXEMPTS_NONE,
    # Schema/shape conformance over ledger lines. An unreadable line, a non-object
    # entry, and an UNKNOWN EVENT TYPE are each findings — the three shapes that
    # would otherwise be the skip. A missing ledger and a missing schema are findings
    # too, which is stronger than the artifact-absent carve-out requires. Gate 5 is
    # never demoted by the MX marker (mx-mode.md § Honor the marker).
    "gate5-ledger": EXEMPTS_NONE,
    # `_requires_human_obpi_attestation` returns True unconditionally — ADR-0.0.36
    # collapsed the kind/lane/sensitivity branching, so there is no arm to take.
    # `_validate_obpi_human_attestation_fields` fails closed on a placeholder
    # attestor, a non-true human_attestation, empty text, and a malformed date.
    "gate5-attestation-absence": EXEMPTS_NONE,
    # Counts `obpi_completion_repudiated` events whose cause is model-induced
    # fabrication. A detector that reports every match, not a gate that judges then
    # admits: the cause filter selects which events ARE the signal.
    "grader-gaming": EXEMPTS_NONE,
    # Asserts one frontmatter marker on one pool ADR. Both arms return exit 3 — a
    # MISSING pool ADR is a finding, not a skip, so even the artifact-absent path
    # fails closed.
    "dispatch-absorption-marker": EXEMPTS_NONE,
    # Scans for stale pipeline markers, orphan receipts, and expired locks. An
    # unreadable receipt is reported as an orphan and an unreadable lock as expired,
    # so the error paths accuse rather than excuse. `--apply` cleans markers, orphan
    # receipts and the orphan mx-session lock (an expired work lock stays held); it
    # never suppresses.
    "preflight": EXEMPTS_NONE,
    # Scores four disciplines against an IN-CODE check table and exits non-zero on
    # any required failure or a sub-2.0 overall score. The `required` bit is a fixed
    # property of each check definition and the floor is a threshold — neither is
    # project-settable, and every failure is reported in `issues` regardless. Contrast
    # `skill-audit`, whose identical split is gated on an off-by-default `--strict`.
    "readiness-audit": EXEMPTS_NONE,
    # Grammar + completeness over committed pool interview records. A record the
    # audit CANNOT READ is a finding by explicit design (the GHI #736 correction).
    # `question.required` and the per-question validator set are fixed in
    # ADR_QUESTIONS, the single authority the CLI loader also reads.
    "pool-interview-schema": EXEMPTS_NONE,
    # --- OBPI-0.35.0-06 (2026-09-11) ----------------------------------------
    # Grades every committed rendition's `corpus-owned` sections against a
    # regeneration from the effective corpus; drift is always a finding, and
    # `verify_candidate_against_declaration`'s owned-drift, partition and
    # entry-liveness checks are likewise unconditional. Three things read at
    # first glance like admit paths and are not:
    #
    # 1. MX-checkpoint severity resolution (`_checkpoint.resolve` /
    #    `_disposition.grounds`, advisory inside the hangar, fail-closed
    #    outside). This is the platform's UNIFORM honor-the-marker behaviour,
    #    not a path this gate's own code opens: every claim in this map that
    #    runs through `gz check` (`commands/quality.py::_apply_mx_seam`) or
    #    `gz validate --<scope>` (`validate_cmd.py`'s `checkpoint.blocks` at
    #    line ~887) is demoted by the identical marker at the identical
    #    `_mx_levels.ERROR` unless pinned CRITICAL/`GATE5_INVARIANTS` — that
    #    includes `wheel-path-literals`, `kind-invariance`, `line-endings`,
    #    and every other `EXEMPTS_NONE` claim above. If honoring the shared
    #    hangar marker counted as a per-claim admit path, no claim in this
    #    file could ever be `EXEMPTS_NONE`. This gate calling
    #    `_checkpoint.resolve` INSIDE its own function body (rather than
    #    relying solely on the CLI wrapper) only makes the same platform-wide
    #    behaviour reach OBPI-0.35.0-07's direct `generate_candidate`/publish
    #    callers too — it introduces no admit path beyond the floor every
    #    claim already carries. Contrast `skill-audit`'s `--strict`: that flag
    #    changes what its OWN validator counts as a violation, independent of
    #    MX entirely — a genuine gate-specific exemption, unlike this one.
    # 2. A declared-but-uncommitted lineage sidecar is reported UNGRADED, never
    #    failed (operator ruling 2026-09-11) — an artifact-absent return
    #    ("no committed lineage to compare against"), the same shape
    #    `invariant-coherence` above is declared `none` for.
    # 3. Sections the ownership declaration marks `unowned` are never even
    #    compared — a scope predicate (which sections this gate examines),
    #    not an admission of a violation it found.
    "rendition-lineage": EXEMPTS_NONE,
    # Delivery arm of the session-green gate (GHI #851). Every declared hook type
    # not installed is a finding; which types exist is read from the config, a scope
    # predicate. A recording hook's absence is advisory by a FIXED code property
    # (`_RECORDING_HOOK_TYPES`), outside the judged set, not an admission. The CI
    # opt-out lives at the CLI adapter (`_delivery_arm_enabled`), never in this gate.
    "session-green-gate-delivery": EXEMPTS_NONE,
    # --- GHI #1007 ------------------------------------------------------------
    # The population inventory ADMITS every claim on its disclosed list, which is an
    # exemption by the bar above; the control that exercises it is registered.
    "population-controls": "population-controls-disclosed",
    # The admit control itself: a membership test with no further admit path.
    "population-controls-disclosed": EXEMPTS_NONE,
    # --- GHI #1155 ------------------------------------------------------------
    # The enrollment inventory ADMITS every scope on its disclosed list, an exemption by
    # the bar above; the control that exercises it is registered. The admit control is
    # a membership test with no further admit path.
    "gate-enrollment": "gate-enrollment-disclosed",
    "gate-enrollment-disclosed": EXEMPTS_NONE,
    # --- GHI #996 -------------------------------------------------------------
    # A qualifying walkthrough under artifacts/justify/ ADMITS a triggered evaluation
    # the gate would otherwise fail: a project-controllable file, an exemption by the
    # bar above. Its admit path was exactly where the gate once took a filename as
    # reasoning. Thresholds and the no-evaluation return are scope and absence.
    "evaluation-justify-binding": "evaluation-justify-binding-qualified",
    # The admit control itself: the qualifier is one predicate with no further admit path.
    "evaluation-justify-binding-qualified": EXEMPTS_NONE,
    # --- GHI #808 -------------------------------------------------------------
    # A same-file slot in data/tautological_test_waivers.json discharges an op the
    # declining target would otherwise count as debt: a waiver table, an exemption
    # by the bar above. The start count and decline rate are threshold parameters.
    "tautological-debt": "tautological-debt-waived",
    # The admit control itself: slot accounting is one count with no further admit path.
    "tautological-debt-waived": EXEMPTS_NONE,
    # --- GHI #1191 ------------------------------------------------------------
    # The kill sweep runs every registered canary and admits no outcome but `killed`.
    # The grandfather roster belongs to the binding check (a claim with no canary),
    # which this step does not run, and a project with no registry has nothing to sweep.
    "guard-canary-sweep": EXEMPTS_NONE,
    # --- RO-9 tranche 5 -------------------------------------------------------
    # uv reads `[tool.uv.audit] ignore` and `ignore-until-fixed` from pyproject.toml
    # and admits each advisory they name: a project-controlled input, so the step's
    # exemption is exercised by a registered admit-half control.
    "supply-chain-audit": "supply-chain-audit-ignored",
    # The admit half runs the same step and admits nothing of its own.
    "supply-chain-audit-ignored": EXEMPTS_NONE,
    # --- GHI #1063 ------------------------------------------------------------
    # Each ratchet admits a finding its shrink-only baseline discloses:
    # data/validator_reachability_grandfather.json and
    # data/ledger_vocabulary_grandfather.json are grandfather tables, exemptions by
    # the bar above. Inertness's fresh-project producer probe is NOT an admit path
    # of the same kind: it runs a registered producer in code and admits only a
    # type that producer verifiably emits, which no project input can widen.
    "validator-reachability": "validator-reachability-disclosed",
    "validator-reachability-disclosed": EXEMPTS_NONE,
    "ledger-vocabulary-inertness": "ledger-vocabulary-inertness-disclosed",
    "ledger-vocabulary-inertness-disclosed": EXEMPTS_NONE,
    # --- GHI #803 -------------------------------------------------------------
    # The floor reads mkdocs.yml (and its INHERIT chain) against an in-code table;
    # the only non-finding return is "no mkdocs.yml" — nothing to compare.
    "docs-build-validation-floor": EXEMPTS_NONE,
}
