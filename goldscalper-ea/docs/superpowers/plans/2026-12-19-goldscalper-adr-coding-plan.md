# GoldScalper ADR and Coding Documentation Implementation Plan

> **For agentic workers:** Follow this plan task-by-task. Do not modify MQL5 strategy code in this plan. Steps use checkbox syntax for tracking.

**Goal:** Produce an internally consistent, reviewable ADR/documentation set that resolves verified specification conflicts, preserves open strategy decisions, and defines the B0 coding contract.

**Architecture:** ADR-002 remains the only normative architecture source. Amendment records provide traceability and are incorporated into ADR-002; decision, evaluation, coding, and roadmap documents remain subordinate specifications. Audit evidence is verified before acceptance, and proposed strategy values remain open until owner approval.

**Tech Stack:** Markdown; GitHub repository; MQL5 and Python source references for contract verification; existing repository CI and Python test tooling for relevant checks.

**Spec:** `docs/superpowers/specs/2026-12-19-goldscalper-adr-design.md`

## Global Constraints

- Preserve the top-level strategy flow: `Market → Signal → Risk → Trade`.
- Do not silently change strategy rules, formulas, thresholds, sessions, risk limits, or parameter values.
- ADR-002 is the only normative architecture source.
- Keep audit labels `[V]`, `[I]`, and `[U]` attached to findings until resolved.
- Keep G-01 through G-30 open until explicitly approved by the strategy owner.
- Keep CSV telemetry passive; logging must not change trading state.
- Do not implement MQL5 strategy code as part of this documentation plan.
- MetaEditor MT5 compilation must be verified in the user's MT5 environment; never infer success from Python tests or lint.
- Do not merge PR #3 or declare B0 complete as part of this plan.

## Review Focus

- Conflicting or duplicated decision ownership: verify that SignalBuilder, TradePlanner, RiskGate, BasketManager, and ExitManager have exactly one owner per decision.
- Temporal ambiguity: test written definitions for T2/T3/T4/T5 timing, bar identity, and confirmation-window cancellation.
- Zone geometry ambiguity: require a complete transition table before accepting zone state-machine changes.
- Per-OP execution edge cases: test independent fill/cancel/skip/close states and basket-level BE/SL/flatten interactions.
- Evaluation leakage and false sample counts: ensure split boundaries, trial accounting, run compatibility, and holdout rules are explicit and cannot be silently bypassed.

---

### Task 1: Draft and reconcile architecture amendments

**Files:**
- Create: `docs/amendments/ADR-002-A01-decision-ownership.md`
- Create: `docs/amendments/ADR-002-A02-zone-state-machine.md`
- Create: `docs/amendments/ADR-002-A03-basket-execution.md`
- Create: `docs/amendments/ADR-002-A04-risk-guard.md`
- Modify: `docs/adr-002-alur-logika.md`
- Test/reference: `src/MQL5/Include/GoldScalper/Core/Types.mqh`
- Test/reference: `src/MQL5/Include/GoldScalper/Config/Constants.mqh`
- Test/reference: `docs/state-machine.md`, `docs/architecture.md`, `docs/open-items.md`

**Interfaces:**
- Consumes: audit findings L-01 through L-14; current ADR-002 §§2–6, §9, §11–12; existing MQL5 type and constant contracts.
- Produces: reviewable amendment draft records with proposed owner/dependency tables, transition matrices, enum/reason mappings, invariants, and acceptance scenarios. They remain DRAFT/PROPOSED until all owner decisions are resolved and approved.

- [x] **Step 1: Verify each L finding against its cited ADR section and source contract.** Record verified evidence separately from inference and proposal.
- [x] **Step 2: Draft A01 for L-01, L-02, L-10, L-11, and L-12.** Define SignalContext, TradePlanner ownership, signal versus entry-attempt decisions, exact T5 timing, CSV reason mapping, and required shared-type fields. Do not invent unresolved formulas.
- [x] **Step 3: Draft A02 for L-03, L-04, and L-06.** Define confirmation-window identity/lifecycle, touch semantics and limit behavior, and a complete zone geometry/state transition table. Keep any strategy choice requiring owner input marked OPEN.
- [x] **Step 4: Draft A03 for L-08, L-09, and L-13.** Separate exit and modify reasons; define per-OP state and basket flags; enumerate fill/cancel/skip behavior for spread, margin, and news cases.
- [x] **Step 5: Draft A04 for L-05 and L-07.** Resolve the DD-table ownership/reference loop only after threshold approval; separate Friday entry blocking from broker-close flattening; define one guard snapshot and its consumers.
- [ ] **Step 6: Incorporate only owner-approved normative decisions into ADR-002.** Add §12 history entries and update status. Keep unapproved proposals outside normative clauses.
- [ ] **Step 7: Run consistency review.** Verify every table, enum, reason, state, and dependency reference agrees across ADR-002 and amendment records.

**Acceptance:** Every L finding has a disposition or explicit unresolved status with evidence; no proposal is treated as normative; remaining owner-dependent conflicts are explicitly blocking and cannot be implemented.

### Task 2: Build the strategy decision register

**Files:**
- Create: `docs/decisions/strategy-decision-register.md`
- Modify: `docs/open-items.md` (only to replace stale references or link to the register)

**Interfaces:**
- Consumes: G-01 through G-30 and unresolved items from L/O findings.
- Produces: traceable OPEN/PROPOSED/APPROVED/INCORPORATED decision records.

- [x] **Step 1: Create one record for each G-01 through G-30.** Include exact question, affected batch, source evidence, owner, status, decision date, and ADR-002 reference.
- [x] **Step 2: Add an explicit prohibition on inferred defaults.** Missing ATR periods, zone dimensions, TP/BE formulas, score weights, session limits, margin/spread thresholds, and other strategy values must remain OPEN.
- [x] **Step 3: Reconcile the existing open-items list.** Preserve all valid unresolved items and remove only demonstrably stale duplicates.
- [x] **Step 4: Verify status transitions. APPROVED is not equivalent to INCORPORATED; require an ADR-002 section reference before the latter status.

**Acceptance:** All G-01 through G-30 are present, none is silently closed, and each approved item has a traceable incorporation reference.

### Task 3: Specify CSV evaluation and anti-overfitting controls

**Files:**
- Create: `docs/evaluation/csv-evaluation-protocol.md`
- Create: `docs/evaluation/dataset-manifest-spec.md`
- Create: `docs/evaluation/trial-ledger-spec.md`
- Modify: `docs/csv-schema.md` only after the proposed schema changes are approved

**Interfaces:**
- Consumes: O-01 through O-14; ADR-002 §§7–8; current `docs/csv-schema.md` and `docs/parameters.md`.
- Produces: passive telemetry contract, dataset compatibility key, frozen split protocol, trial accounting contract, and schema change proposal.

- [x] **Step 1: Map every O-01 through O-14 finding to a control or documented rejection.
- [x] **Step 2: Specify passive counterfactual signal outcomes. Define horizon, MFE/MAE, hypothetical R, exit semantics, censoring, and the guarantee that telemetry cannot affect EA decisions.
- [x] **Step 3: Specify `entry_attempts` separately from final `signals`. Define append-only ownership and signal-to-attempt relationship.
- [x] **Step 4: Specify `trial_ledger` and duplicate-run rejection. Count kept and discarded candidates; do not derive `n_trials` from unique parameter hashes.
- [x] **Step 5: Specify `split_manifest.json` and holdout protection. Freeze split boundaries before tuning, define one-time final holdout use, and define purging/embargo requirements.
- [x] **Step 6: Specify dataset compatibility fields. Include logic/constants identity, symbol, tester model, history source, spread assumptions, deposit/leverage, news file identity, and research risk mode where applicable.
- [x] **Step 7: Mark all unapproved statistical thresholds as OPEN. Do not invent stability percentages, bootstrap acceptance bounds, stress costs, or multi-test thresholds.
- [x] **Step 8: Reconcile the CSV schema proposal with ADR-002 §7 versioning rules. Apply schema changes only after approval.

**Acceptance:** Every O finding has a control or explicit block; no unresolved leakage path is presented as safe; all experiment attempts are specified for accounting; telemetry remains passive by design and has a differential test requirement.

### Task 4: Write the B0 coding contract and roadmap

**Files:**
- Create: `docs/coding/ADR-CODING-B0.md`
- Create: `docs/coding/implementation-roadmap.md`
- Test/reference: `.github/workflows/ci.yml`
- Test/reference: `tools/param_hash.py`, `tools/make_set.py`, `scripts/lint_includes.py`
- Test/reference: `src/MQL5/Experts/GoldScalper/GoldScalper.mq5`, `src/MQL5/Include/GoldScalper/Logging/CsvWriter.mqh`

**Interfaces:**
- Consumes: D-01 through D-09, finalized ADR-002 contracts, and the B0 gates in ADR-002 §9.
- Produces: implementation-only work packages with exact file scope, test evidence, MetaEditor verification boundary, and B0 acceptance checklist.

- [ ] **Step 1: Verify D-01 through D-09 against current code and CI files.**
- [x] **Step 2: Specify production hash parity. Include constants extraction, precision policy, raw parameter representation, separation of `param_hash` and `run_fingerprint`, and five real `.set` golden cases.
- [x] **Step 3: Specify CSV writer remediation. Cover concurrent file access, token sanitization, argument-order safety, deinitialization reason handling, run ID uniqueness, initialization failure, and column validation.
- [x] **Step 4: Specify dependency lint behavior. Match ADR-002 §3.1, include Scripts roots, distinguish standard-library includes, and verify stub includes.
- [x] **Step 5: Specify UTF-16 LE `.set` parsing and fixture coverage.
- [x] **Step 6: Specify single-source versioning and repository cleanup. Preserve ZIP/folder cleanup as an explicit reviewed operation, not an unverified deletion.
- [ ] **Step 7: Specify CI for the repository's SHA-256 object format.** Verify the selected checkout strategy against current GitHub Actions support before choosing it; include lint and pytest and state the MetaEditor compile limitation.
- [x] **Step 8: Define B0 exit gates. MetaEditor compile evidence, lint, five-case production hash parity, green CI, and repository hygiene must each have independent evidence.
- [x] **Step 9: Map B1–B8 dependencies in the roadmap. Do not schedule a dependent batch before its ADR and acceptance prerequisites are approved.

**Acceptance:** D-01 through D-09 each have an implementation task and objective verification; no strategy behavior is changed by B0 remediation.

### Task 5: Cross-document consistency and audit handoff

**Files:**
- Modify: `docs/adr-002-alur-logika.md`
- Review: all files created in Tasks 1–4
- Review: `docs/architecture.md`, `docs/state-machine.md`, `docs/roadmap.md`, `docs/parameters.md`, `docs/csv-schema.md`, `docs/open-items.md`

**Interfaces:**
- Consumes: all approved amendment, decision, evaluation, and coding documents.
- Produces: consistent documentation set and audit-ready handoff checklist.

- [ ] **Step 1: Search all documents for duplicate or contradictory normative rules.**
- [ ] **Step 2: Verify every cross-reference and path.**
- [ ] **Step 3: Verify every L, G, O, and D identifier has a disposition and traceability path.**
- [x] **Step 4: Verify unresolved strategy decisions remain OPEN and are not embedded as defaults in code specifications.
- [ ] **Step 5: Run repository documentation checks and existing CI-relevant checks; report any check that cannot be run.**
- [ ] **Step 6: Prepare an audit handoff summary listing document versions/commit, changed paths, unresolved owner decisions, acceptance evidence, and explicit audit questions.**
- [x] **Step 7: Stop and request independent audit.** Do not proceed to MQL5 implementation until audit findings are reviewed and owner approvals are complete.

**Acceptance:** A reviewer can trace each audit finding from evidence to amendment, ADR-002, coding/evaluation specification, and acceptance test without encountering conflicting sources of truth.

---

## Execution boundary

This plan creates and reconciles documentation only. It does not implement MQL5 strategy behavior. Once the documentation set is consistent and the independent audit is complete, prepare a separate code implementation plan for the approved B0 changes. User approval is required before code implementation.


---

## Execution record — 2026-12-19

**Documentation drafting:** Completed for the amendment, decision, evaluation, coding and audit-handoff artifacts listed below.

**Created:**
- `docs/amendments/ADR-002-A01-decision-ownership.md`
- `docs/amendments/ADR-002-A02-zone-state-machine.md`
- `docs/amendments/ADR-002-A03-basket-execution.md`
- `docs/amendments/ADR-002-A04-risk-guard.md`
- `docs/decisions/strategy-decision-register.md`
- `docs/evaluation/csv-evaluation-protocol.md`
- `docs/evaluation/dataset-manifest-spec.md`
- `docs/evaluation/trial-ledger-spec.md`
- `docs/coding/ADR-CODING-B0.md`
- `docs/coding/implementation-roadmap.md`
- `docs/audit/independent-audit-handoff.md`

**Updated:**
- `docs/adr-002-alur-logika.md`: added amendment/subordinate-specification register and history entry; no strategy formula, threshold or behavior was changed.
- `docs/open-items.md`: aligned as an index to the G-01..G-30 decision register.
  
**Verification performed:** Created/updated files were fetched back from the target branch; all 12 G decisions were present; the CSV protocol now maps O-01..O-14 individually; the audit handoff defines six separate audit types (A–F); ADR-002 history formatting was re-fetched and corrected.

**Not performed / not claimed:** No MetaEditor compilation, MT5 runtime parity, CI execution, MQL5 implementation, or B0 gate certification was performed in this documentation phase. Those remain separate evidence requirements. No PR merge is authorized.

**Audit readiness:** The documentation set is prepared for independent review using `docs/audit/independent-audit-handoff.md`. Readiness means the documents can be audited; it does not mean the proposals are approved, the architecture is conflict-free, or B0 is complete.


---

## Audit remediation record — 2026-12-20

**Audit input:** `docs/audit/independent-audit-report-2026-12-19.md`, audited HEAD `21cd7bd0ad25a77263de25783c392b94fe978e91e0ba99998fb4c94b955a4eab`.

**Documentation-only remediation drafted:**
- Reworked A01–A04 in response to AR/TS/RS findings; A01/A02/A03 remain DRAFT where owner decisions or complete accepted semantics are missing.
- Added A05 (hash identity) and A06 (CSV schema/provenance) as PROPOSED amendments for AR-06/CV-04/CV-08.
- Expanded strategy decision register to G-01..G-30; every item remains OPEN.
- Rewrote evaluation protocol, dataset manifest and trial ledger for CV-01..CV-09, including two-phase split freeze and MT5 optimizer pass accounting.
- Revised B0 coding contract, added proposed machine-readable dependency manifest, and expanded roadmap prerequisites.
- Added governance/L-14 record, updated CONTRIBUTING, added legacy-document banners, repaired README/hash-doc literal newlines, and added a changelog note.
- ADR-002 history now records A05/A06 as proposals only; no normative hash/schema/strategy rule was changed.

**Not completed / remains blocking:**
- A01/A02/A03 are not ready for owner approval because G-14..G-20 and G-29/G-30 remain unresolved.
- A05/A06 require G-22/G-23 and owner approval before any hash or schema implementation.
- No MQL5 source, Python tool, CI workflow or test code was changed in this remediation.
- No MetaEditor compile, MT5 parity, CI run on current HEAD or repository archive disposition was verified.
- ADR §7/§8.4 normative change remains pending; do not implement conflicting subordinate specs.
- Full cross-document lint/consistency verification is still pending; the independent report identified further work rather than certifying the docs as approved.

**Audit verdict:** The report is acknowledged and addressed as a remediation backlog. This record does not claim that the 45 findings are all closed or that B0 is ready to merge.


### Additional artifact inventory after the independent audit

The remediation phase also created/updated:
- `docs/amendments/ADR-002-A05-hash-identity.md` (PROPOSED).
- `docs/amendments/ADR-002-A06-csv-schema.md` (PROPOSED).
- `docs/coding/dependency-manifest.json` (PROPOSED; not yet authoritative for lint).
- `docs/governance/adr-governance-and-repository-hygiene.md`.
- `docs/audit/independent-audit-report-2026-12-19.md` (archived source report).
- `docs/audit/remediation-register-2026-12-20.md` (all 45 new findings tracked individually).

The contribution guide, README, CHANGELOG, hash reference and legacy summaries were also aligned or annotated. No MQL5, Python implementation, test or CI workflow source was changed.
