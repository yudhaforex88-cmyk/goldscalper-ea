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

## 9. Explicit O-01 through O-14 traceability

The table below maps each original audit finding to a control. A proposal in the final column is not an approved numeric threshold or strategy decision.

| Finding | Required control in this protocol | OPEN / approval boundary |
|---|---|---|
| O-01 | Passive counterfactual MFE/MAE/R outcomes for rejected signals, with fixed horizon and censor_reason; never label as realized trades | Horizon, price-side convention, hypothetical exit and R denominator require approval |
| O-02 | Pre-registered trial_ledger; count every attempted candidate, including discarded/failed; never count unique hashes only | Trial identity and technical retry grouping must be implemented/tested |
| O-03 | Freeze and hash split_manifest before first trial; keep final three-month holdout sealed; record MT5 optimization/forward/visual modes | Holdout access control and operator process require independent verification |
| O-04 | Report OP and basket counts separately; use basket as the independent aggregation unit where OPs share a basket SL | Exact interpretation of ADR's "200 trades per period" and period definition remain OPEN under G-12 |
| O-05 | Compatibility key includes logic/constants, symbol, tester model, history source/quality, spread mode, deposit, leverage and news-file identity; reject unspecified tester model for final selection | Final selection should use real-tick modeling as proposed by auditor; owner/audit approval and reproducible MT5 evidence required |
| O-06 | Freeze and fingerprint every behavior-affecting constant before first dataset; a change creates a new constants identity and experiment family | Missing strategy constants (sessions, spread/margin, score weights, DD table, zone geometry) remain OPEN; do not fabricate values |
| O-07 | Predeclare neighbor definition and stability analysis before seeing results; record every neighbor trial | Auditor's ±1-step and X%/Y% criteria are proposals only; X/Y remain OPEN and must be predeclared |
| O-08 | Report R per basket and risk mode; distinguish fixed-risk research comparison from production-risk validation; report uncertainty and multiple-testing context | Bootstrap method, clustering, correction method and all acceptance bounds require pre-registration; do not invent cutoffs |
| O-09 | Label records by signal decision time; purge baskets crossing split boundaries; handle zone/window/equity state carry-over explicitly; apply embargo based on approved lock and maximum basket horizon | Reset-vs-warmup policy and exact embargo duration remain OPEN until horizons and state policy are approved |
| O-10 | Record stressed spread/slippage/commission assumptions in manifest and trial ledger; report base and stressed results separately | Auditor's example stress multipliers are [U], not adopted. No stress factor or pass threshold is set here |
| O-11 | Store regime descriptors with zone/signal context and report performance by predeclared time/regime slices | Feature definitions and any concentration limits remain OPEN; each exploratory slice is a trial |
| O-12 | Store news file SHA-256, source and version in config/dataset provenance; include in compatibility key | A missing or mutable news identity makes the run ineligible for cross-run selection |
| O-13 | Freeze analysis plan and planned slices/hypotheses before inspecting results; add each post-hoc slice/hypothesis to trial_ledger | No unregistered exploratory claim may be presented as confirmatory evidence |
| O-14 | Compute deterministic run_key from full parameters, compatibility key and data interval; ingest rejects duplicate run_key unless explicitly registered as a distinct run | Canonical run_key serialization and retry semantics require implementation tests |

The O-07 stability percentages, O-08 inferential cutoffs, O-10 stress magnitudes, O-11 concentration limits and O-09 embargo duration are deliberately not assigned values in this document.
