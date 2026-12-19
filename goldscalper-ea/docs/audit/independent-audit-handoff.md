# Independent Audit Handoff — GoldScalper EA ADR and Coding Documentation

**Status:** Ready for independent documentation/specification audit.  
**Branch:** `build/b0-foundation`  
**PR:** #3 (open, draft; not approved for merge).  
**Scope boundary:** Documentation and contracts only. No MQL5 strategy behavior was implemented by this documentation work.

## 1. Audit types requested

The audit team should perform the following reviews as separate workstreams and report separate verdicts. Do not collapse them into one general “pass”.

### A. Architecture and ADR consistency audit

**Files:** `docs/adr-002-alur-logika.md`, `docs/amendments/ADR-002-A01-*.md` through A04, `docs/architecture.md`, `docs/state-machine.md`.

**Check:**
- ADR-002 is the only normative architecture source; amendments and subordinate documents do not create competing sources of truth.
- Decision ownership is singular across Market → Signal → Risk → Trade.
- SignalBuilder, TradePlanner, RiskGate, BasketManager, ExitManager and OrderExecutor have non-overlapping responsibilities.
- Every L-01 through L-14 finding has a traceable disposition or is explicitly unresolved.
- Proposed amendments do not silently become normative or alter strategy rules without owner approval.

**Required output:** verified conflicts, missing ownership, contradictory clauses, severity, exact file/section, and a minimal corrective proposal.

### B. Temporal and state-machine audit

**Files:** ADR-002 §§4–6, amendments A02/A03/A04, `docs/state-machine.md`.

**Check:**
- T0–T6 order, closed-bar indexing, T5 signal validity and retry semantics.
- H1/M30/M5 event ordering and confirmation-window identity, cancellation, count boundary and expiry.
- Zone geometry predicates, directional support/resistance behavior, touch counting, ranking/removal and INVALID lock lifecycle.
- Per-OP lifecycle and basket aggregation for OP1/OP2/OP3; partial fills, skipped fills, cancellation, broker rejection, partial closes and cooldown.
- Cancel-before-fill precedence and guard behavior that never blocks protective close/modify.
- Friday entry block and Friday flatten are independently timed and use a consistent broker/session snapshot.

**Required output:** transition tables or counterexample traces for every defect; identify any behavior that cannot be determined from current approved rules.

### C. Risk and strategy-decision boundary audit

**Files:** ADR-002 §§5–6, amendment A04, `docs/decisions/strategy-decision-register.md`, `docs/open-items.md`.

**Check:**
- DD table has one normative owner and no invented thresholds/hysteresis.
- Risk snapshot, daily lock, equity peak and deposit/withdrawal handling are coherent.
- G-01 through G-12 remain OPEN unless there is explicit owner evidence.
- Any implementation requirement depending on an OPEN decision is correctly blocked.
- RiskGate covers new exposure/fills, not protective exits.

**Required output:** list all owner decisions required before B1–B8, with no inferred defaults.

### D. CSV, dataset and anti-overfitting audit

**Files:** `docs/csv-schema.md`, `docs/evaluation/csv-evaluation-protocol.md`, `docs/evaluation/dataset-manifest-spec.md`, `docs/evaluation/trial-ledger-spec.md`, ADR-002 §§7–8.

**Check:**
- Signals rejected by the strategy and subsequent entry attempts are not conflated.
- Counterfactual outcomes are labeled hypothetical, censored correctly and never counted as realized trades.
- Run provenance and compatibility dimensions are sufficient to prevent incompatible pooling.
- Split manifest is frozen before tuning; forward labels cannot leak across split boundaries; final holdout is used once.
- Trial count includes attempted discarded/failed candidates and is not computed from unique hashes.
- OP vs basket sample-count denominators are explicit.
- Logging remains passive and cannot change EA state.
- Every O-01 through O-14 finding has a control or a documented unresolved disposition.

**Required output:** leakage/counterfactual/trial-accounting counterexamples and a pass/fail matrix for O-01..O-14.

### E. B0 coding-contract and build-readiness audit

**Files:** `docs/coding/ADR-CODING-B0.md`, `docs/coding/implementation-roadmap.md`, `src/MQL5/Include/GoldScalper/Core/Types.mqh`, `src/MQL5/Include/GoldScalper/Config/Constants.mqh`, `tools/param_hash.py`, `scripts/lint_includes.py`, `.github/workflows/ci.yml`, relevant CSV writer and EA bootstrap sources.

**Check:**
- D-01..D-09 each map to a specific task and objective test.
- Hash identity separates optimized parameters from constants, logic and runtime/build provenance; precision is injective or rejects unsupported precision.
- Constants fingerprint covers behavior-affecting values without accidental telemetry coupling.
- CSV writer error handling, concurrency, sanitization, IDs and schema validation are testable.
- Lint covers all project source roots and distinguishes standard includes.
- .set UTF-16 LE handling has real fixtures.
- Version sources, CI checkout behavior and repository cleanup are explicit and evidence-based.
- The roadmap blocks dependent batches when required strategy decisions remain OPEN.

**Required output:** D-01..D-09 pass/fail matrix, missing tests and exact implementation prerequisites.

**Important build boundary:** This document audit is not a MetaEditor compile. MetaEditor compile and MQL5/Python parity must be evidenced in the user's Windows MT5 environment. Do not mark those gates passed based on Python tests, lint or document review.

### F. Governance and repository hygiene audit

**Files:** ADR-002 §12–13, all amendment/decision/evaluation/coding docs, design spec and implementation plan, PR #3.

**Check:**
- Traceability from finding → disposition → document → acceptance test is intact.
- Proposed/approved/incorporated status is used correctly.
- No duplicate or stale normative rule remains in subordinate docs.
- Paths and cross-references resolve.
- PR #3 remains unmerged until all B0 gates are independently evidenced.
- ZIP and duplicate directory cleanup is inspection-led; no source data is deleted without review.

**Required output:** document inventory, broken-link/reference list, governance defects and repository hygiene evidence.

## 2. Required audit reporting format

For every finding, report:
- ID (retain L-/G-/O-/D- identifier where applicable; otherwise assign a new stable ID);
- classification: **[V] verified**, **[I] inference**, or **[U] proposal**;
- severity and whether it blocks implementation;
- exact file path and section/line;
- evidence or reproducible counterexample;
- expected behavior under the currently approved strategy rules;
- proposed minimal correction;
- whether the correction requires strategy-owner approval.

Do not convert an auditor's proposal into an approved strategy decision.

## 3. Owner decisions that remain OPEN

At minimum, the strategy owner must decide G-01..G-12. These include ATR policy, rollover, zone geometry, TP/BE/R, score weights, session/spread/margin thresholds, request hash/slippage policy, tolerance_used, equity peak adjustments, zone counter retention and INVALID lock semantics.

Any additional unresolved numeric or formula policy found by the auditors must be added to the register rather than filled with an inferred default.

## 4. Current evidence and limitations

- The documentation set has been committed to `build/b0-foundation`; verify the exact current branch head and PR diff before starting the audit.
- The previous independent audit identified B0 gates that require local MT5 evidence: MetaEditor compile and production MQL5/Python parity.
- Documentation review does not certify executable MQL5 behavior.
- This handoff does not authorize merging PR #3 or starting strategy implementation.

## 5. Exit criteria for this audit phase

1. Separate verdicts for audit types A–F.
2. All blocking findings have a disposition and owner.
3. Strategy-owner decisions are explicitly recorded; no inferred defaults.
4. ADR-002 is updated before any approved normative rule is implemented.
5. A separate code implementation plan is prepared and approved before MQL5 changes.
