# ADR-002-A06 — CSV event families, schema versioning and provenance

**Status:** Proposed amendment — schema proposal only; not normative until owner approval.  
**Date:** 2026-12-20  
**Findings:** AR-04, AR-05, AR-06, CV-01 through CV-05, CV-08, CV-09.

## 1. Current conflict and migration boundary

[V] ADR-002 §7.2 defines major/minor CSV versioning. Current signals.reject_reason includes signal, risk-gate and expiry outcomes in one field. A01 separates signal decisions from entry attempts, which changes the meaning of the existing field.

[U] Moving downstream reasons out of signals is a semantic change and therefore requires a proposed new major schema version for the affected family. The proposal is signals schema major 2.0. No current CSV is reinterpreted and no schema migration is applied until this amendment is approved and incorporated.

## 2. Proposed event families

Each event record carries schema_version, run_id, stable event id and event timestamp. Field types and required/null rules must be encoded in a machine-readable schema before implementation.

### 2.1 signals (proposed major 2.0)
- Keys: run_id, signal_id, zone_id, processed_m5_bar_time, decision_time.
- Context: mode, direction, score_profile, score_total, score_component_1..4, pattern, mode_at_evaluation, window_id, spread and ATR/context values.
- Decision: signal_status, signal_reject_reason.
- Link: candidate trade_plan_id where available.
- Excludes: downstream guard/lot/order rejection reasons, signal expiry after a signal was accepted, pending-fill outcomes.

### 2.2 entry_attempts (new event family)
- Keys: run_id, attempt_id, signal_id, basket_id (nullable for pre-basket OP1), op_index, attempt_kind, decision_time.
- Context: bar_time, stage, requested_volume, price_reference, guard_mask, request_hash.
- Result: result, entry_reject_reason, broker_retcode, filled_volume, remaining_volume.
- One row per consequential decision/transition, not every unchanged tick. Retry policy remains G-15/G-20 OPEN.

### 2.3 counterfactual_outcomes (proposed required for T2 threshold selection)
- Keys: run_id, outcome_id, signal_id, data_split_id.
- Context: approved horizon identity, price-side convention, eligibility classification and contemporaneous basket/guard context.
- Outcome: hypothetical entry/exit reference, MFE, MAE, hypothetical R, exit reason, censor reason and computation version.
- Records are explicitly hypothetical and never counted as realized OP/basket trades.
- This family is not optional when T2 is selected using offline re-evaluation of rejected/low-score signals. T2 selection is prohibited until G-23 approves the complete counterfactual convention and leakage controls.

### 2.4 baskets and orders
- Basket-level: basket_id, signal_id, zone/mode/risk snapshots, aggregate state, terminal event, start/end/cooldown timestamps.
- Per-OP: op_index, state, requested/filled/remaining/closed volume, planned/fill/close values, SL/TP references, exit/modify/cancel reasons and linked attempts.
- Basket and OP metrics keep denominators distinct. G-04/G-12 govern R denominator and independent sample convention.

### 2.5 trial_ledger
- One record for every registered research trial or optimizer pass under the approved G-27 policy.
- Includes full canonical parameter vector, hypothesis, stage/job identity, run_key, status, disposition and reason.
- Trial count is never inferred from distinct hashes.

### 2.6 dataset inventory, split and run manifests

Separate three artifacts:
1. Pre-run history_inventory_manifest: source, symbol, available data interval/coverage and quality facts, without EA outcomes.
2. Pre-run split_manifest: frozen absolute boundaries and policy bound to the inventory fingerprint.
3. Post-run dataset_manifest: actual included source run ids, actual observed intervals and per-run provenance; references the frozen split but does not determine its boundaries.

A dataset header may contain uniform identity fields. Each run has its own param_hash, run_fingerprint, exact interval, test mode and provenance. Do not store a single param_hash at dataset level when many parameter runs are included.

## 3. Reason taxonomy

Signal rejection, entry-gate rejection, pending cancellation, modify and exit are distinct event types. The exact enum-to-token mapping is proposed in A01 §6; the full inventory and schema are not final until all reason enums/tokens are versioned and tested.

## 4. Split and holdout controls

- Freeze the history inventory and absolute split boundaries before the first EA trial.
- Development, acceptance and optimization runs exclude the absolute holdout interval.
- The final holdout is run once as a separate sealed evaluation for the final candidate.
- The “last three months” rule must resolve to explicit dates at freeze time; it must not shift silently when the dataset is extended.
- B3–B6 acceptance backtests use development dates only; they are not permission to inspect the final holdout.
- Purge baskets/outcome horizons that cross split boundaries and apply embargo derived from approved horizon/lock/basket lifecycle (G-23/G-26).

## 5. Compatibility and identity hierarchy

A05 defines the proposed identity hierarchy. This amendment uses it by reference: one compatibility-key schema; per-run param_hash; run_fingerprint for exact build/config; run_key for deduplication. No competing compatibility list may be maintained here.

## 6. Passive telemetry test

[U] Run the same deterministic tester scenario twice with equivalent strategy inputs: once with full telemetry and once with minimal telemetry. Compare ordered signal/basket/order decisions and state transitions. They must be identical; differences in telemetry volume are allowed. Counterfactual look-ahead buffering must not be read by strategy decision code.

## 7. Approval and acceptance

G-23, G-26, G-27 and G-22 remain OPEN. CSV schema 2.0 is proposed only. No current schema or ADR-002 §7 definition is changed until the owner approves A06 and the exact column schema is committed.