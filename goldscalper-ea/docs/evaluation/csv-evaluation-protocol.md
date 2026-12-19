# CSV Evaluation Protocol and Anti-Overfitting Controls

**Status:** Proposed subordinate protocol; ADR-002 remains normative.  
**Findings covered:** O-01 through O-14.  
**Purpose:** Evaluate EA behavior without leaking future information, undercounting experiments, or letting telemetry affect trading.

## 1. Separation of responsibilities

MT5 Strategy Tester generates the actual EA decisions and raw telemetry. Python validates provenance, joins records, constructs datasets, computes evaluation metrics, and manages experiment accounting. Python must not fabricate missing EA decisions or infer fills that were not recorded. CSV logging is passive and must never be read back by the EA as a decision input.

## 2. Required record families

- `signals`: every evaluated signal candidate, accepted or rejected, with source bar and market context.
- `entry_attempts`: every attempt to convert an accepted signal into exposure, including risk-gate rejections, expiry, request rejection, and successful basket creation.
- `zones`: zone identity, geometry, state transitions and touch history.
- `baskets` and `orders`: per-basket and per-OP planned/actual lifecycle, fills, cancellations, close reasons, costs and outcomes.
- `equity_log`: account equity, peak/DD and risk-lock events.
- `config_snapshot` and `run_manifest`: immutable run provenance.
- `counterfactual_outcomes`: optional passive outcomes for rejected/otherwise unexecuted signals, explicitly marked hypothetical and never mixed with realized trades.
- `trial_ledger`: one record per attempted research candidate, including discarded candidates.

Each record must include stable IDs, schema version and run linkage. Keep decision-time facts separate from outcomes learned later.

## 3. Counterfactual outcome semantics

Counterfactual outcomes are observational labels, not trades. Their specification must declare:
- evaluation horizon and its start event;
- price series and bid/ask convention;
- hypothetical entry reference and whether spread/slippage/commission are included;
- MFE/MAE calculation window and price-side convention;
- hypothetical exit rule and hypothetical R denominator;
- censoring when the horizon is truncated by dataset end, missing bars, market closure, or unresolved execution assumptions;
- whether the signal would have been blocked by a contemporaneous basket/guard (recorded context, not reconstructed from future state).

A counterfactual must never be labeled as a filled order or included in realized basket/OP trade counts. If required inputs are absent, outcome is NULL with a reason; do not impute.

## 4. Dataset construction and leakage controls

- Freeze a versioned `split_manifest.json` before any parameter search or candidate selection.
- The manifest records dataset identity, date boundaries, timezone, included symbols, history source, tester model, spread assumptions, and split policy.
- Preserve chronological ordering. Any labels/outcomes using a forward horizon must not cross from one split into another. Apply purge/embargo at least as long as the maximum outcome horizon; the exact duration is derived from the approved horizon, not guessed.
- The final holdout is the last three months as stated in ADR-002 §8.3. It remains sealed until one final candidate is selected under a predeclared protocol.
- Do not use holdout results to adjust rules, features, thresholds, parameter ranges, or candidate selection. If the holdout is inspected and used to change the system, it is consumed and a new untouched holdout is required.
- Do not use OOS/holdout trade-level loss analysis to change logic; ADR-002 currently limits logic changes to IS evidence.
- Do not combine runs with incompatible logic/constants identities, instrument specifications, tester models, history sources, spread assumptions, or account/risk settings.

## 5. Metrics and unit of analysis

Report metrics at both OP and basket level where records permit. Keep denominators explicit:
- realized basket count;
- filled OP count;
- signal count;
- entry-attempt count;
- rejected-signal count;
- counterfactual count (separate);
- research trial count (from trial_ledger, not distinct hashes).

Report profit factor, drawdown, R distribution, MAE/MFE, slippage/costs, exposure and sample counts with period and split labels. ADR-002's stated thresholds (max DD, PF, minimum sample) are carried as existing criteria; this protocol does not create additional statistical cutoffs.

## 6. Research and selection discipline

1. Register each candidate before running it.
2. Record parent candidate, hypothesis, parameter diff, code/logic/constants identity, dataset/split manifest, run IDs, start/end, status and disposition.
3. Count failed, interrupted, abandoned and discarded candidates as trials once they have been attempted.
4. Do not count unique hashes as a proxy for trials: repeated candidates, changed hypotheses, or reruns may be distinct research attempts and must be represented individually.
5. Keep a complete immutable history; corrections append superseding records rather than erasing previous trials.
6. Report all tested candidates and selection criteria, not only the winner.
7. Any threshold not explicitly in ADR-002 or owner-approved is OPEN; do not invent bootstrap confidence bounds, stability percentages, stress-cost multipliers, or multiple-testing cutoffs.

## 7. Reproducibility and audit evidence

A result is reproducible only when raw inputs, EA build/version, param/logic/constants hashes, fractal version, symbol specification, tester model, history provenance, spread/cost assumptions, account settings, split manifest, trial record and pipeline version are retained. Missing provenance means the run is not eligible for comparative selection.

## 8. O-series traceability

O-01..O-14 are addressed by controls in §§2–7: all-candidate telemetry, counterfactual labeling, immutable provenance, chronological split freeze, purge/embargo, one-time holdout, explicit trade/basket denominators, trial ledger accounting, compatibility checks, passive logging, and reproducible reporting. The independent auditor should map each numbered O finding to its exact control and identify any uncovered item before approval.
