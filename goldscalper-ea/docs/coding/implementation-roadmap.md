# GoldScalper Implementation Roadmap

**Status:** Proposed execution ordering; no code changes authorized by this document alone.  
**Normative source:** ADR-002. Strategy decisions in the decision register must be approved before dependent work.

## B0 — Foundation remediation

Prerequisites: ADR-002 and B0 coding contract approved; strategy behavior unchanged.

Work packages:
1. Hash model reconciliation: param_hash, constants_hash, logic_hash, run_fingerprint and request_hash boundaries.
2. MQL5/Python canonicalization and five actual .set golden parity cases.
3. CSV writer reliability and passive G0 provenance.
4. Include lint and dependency contract.
5. UTF-16 LE .set parser and fixtures.
6. Single-source versioning, changelog and documentation hygiene.
7. CI checkout/test workflow and repository hygiene review.
8. Local MetaEditor compile and parity evidence in user's MT5 environment.

Exit gates are exactly those in ADR-CODING-B0 §8. Do not mark B0 complete based on CI alone.

## B1 — Account and time

Prerequisites: G-02 rollover/timezone, broker server/DST policy, G-06 session and broker schedule decisions. Define clock source and deterministic tests before implementing daily reset or Friday schedule.

## B2 — Pivot

Prerequisites: confirmed PivotFractal parameters/version, no-repaint contract, source-buffer contract and fixture data. Validate chart/tester equivalence.

## B3 — Zone and mode

Prerequisites: G-01 ATR policy, G-03 zone geometry, G-10 zone retention, G-11 invalid-zone lock semantics, A02 approval and full transition table. No implementation while directional predicates remain ambiguous.

## B4 — Signal

Prerequisites: G-05 score components/weights, confirmation-window count convention, A01 timing contract, pattern definitions and rejection taxonomy. Implement SIGNAL_ONLY first; no order path.

## B5 — Filters and risk

Prerequisites: G-02/G-06, approved DD thresholds/hysteresis and G-09 equity peak treatment, G-07 request hash and margin/spread semantics. Risk formulas and units must be explicit.

## B6 — Basket execution

Prerequisites: G-04 TP/BE/R formulas, A03 per-OP lifecycle, broker retry/slippage policy, complete scenario matrix and approved close/modify reasons. Keep open/fill gated and exits unblocked.

## B7 — Python pipeline

Prerequisites: frozen CSV schema, dataset manifest, trial ledger, split/holdout protocol, actual data fixtures and tests for schema compatibility and leakage controls.

## B8 — Optimization and forward validation

Prerequisites: B0–B7 accepted, all owner decisions incorporated, data-quality review passed, pre-registered experiment protocol and untouched holdout. Forward test results are reported separately from backtest selection.

## Dependency rules

- A dependent batch cannot begin until its prerequisites are approved and testable.
- Any strategy behavior change requires an ADR-002 amendment before code changes.
- Each batch has one issue/branch, explicit acceptance tests, independent review and reproducible evidence.
- Never infer that an audit proposal is approved.
- No live deployment follows automatically from a passing backtest or optimization result.
