# CSV Evaluation Protocol and Anti-Overfitting Controls

**Status:** Proposed subordinate protocol; ADR-002 remains normative.  
**Findings covered:** O-01 through O-14 and CV-01 through CV-09.  
**Evidence labels:** [V] existing ADR/repository rule; [I] derived risk/counterexample; [U] proposed control requiring approval where it affects strategy/evaluation policy.

## 1. Separation of responsibilities

MT5 Strategy Tester generates actual EA decisions and raw telemetry. Python validates provenance, joins records, constructs datasets, computes evaluation metrics and manages experiment accounting. Python must not fabricate missing EA decisions or infer fills that were not recorded. CSV logging is passive and must never be read back by the EA as a decision input.

## 1A. Local-first operating mode — Owner direction 2026-12-28

The initial workflow is intentionally local:
- MT5 Strategy Tester on the Project Owner's Windows PC produces the actual EA decisions and raw CSV telemetry.
- The existing local Python environment validates and analyzes those CSV files and may prepare candidate `.set` files.
- No dedicated server, Debian/OCI image, remote database, or hosted pipeline is required for this initial workflow.

This operational simplification does not change the normative CSV contract, schema version, parameter identity, strategy rules, or evaluation acceptance criteria. Use the existing approved G0 schema 1.1 and GS-PARAM-HASH-V2 contract unless the Owner separately approves a change. Do not add, remove, rename, or reinterpret columns to make a local tool easier to use.

Distinguish two uses:
1. **Exploratory analysis:** local CSV analysis may help inspect run behavior and prepare provisional parameter candidates. Label such candidates exploratory when required provenance, trial accounting, split protection, or unresolved G-23/G-25/G-26/G-27 controls are not satisfied.
2. **Final candidate selection:** remains subject to the complete applicable ADR-002 and evaluation-protocol requirements, including frozen splits/holdout, trial accounting, required outcome conventions, approved metrics, and independent exact-SHA review. A CSV ranking or generated `.set` alone is not final acceptance.

Every code, test, data-contract, parameter, preset, or documentation change needed for this workflow must be proposed and explicitly approved by the Project Owner in chat before implementation. A change to parameter values/ranges/steps, hash membership/canonicalization, or CSV semantics requires its applicable normative Owner decision and synchronized migration/tests.

## 2. Required record families

- signals: every evaluated signal candidate, accepted or rejected, with source bar and market context.
- entry_attempts: every consequential attempt to convert an accepted signal or pending OP into exposure, including gate rejection, expiry, defer/skip result and broker request outcome. It has basket_id/op_index/attempt_kind keys where available.
- zones: zone identity, geometry, state transitions and touch history.
- baskets and orders: per-basket and per-OP planned/actual lifecycle, fills, cancellations, close reasons, costs and outcomes.
- equity_log: account equity, peak/DD and risk-lock events.
- config_snapshot and run_manifest: immutable run provenance.
- counterfactual_outcomes: outcome labels for eligible unexecuted signal candidates; these are hypothetical and never count as realized trades. This family is required before T2 threshold selection relies on offline evaluation of rejected/low-score signals.
- trial_ledger: one record per registered research attempt/pass under the owner-approved MT5 optimizer policy.

A decision-time fact must remain distinct from an outcome learned later. Do not overwrite a signal rejection with a later gate/entry outcome.

## 3. Counterfactual outcomes — O-01 / CV-01

[V] ADR-002 §7.2(4) relies on recorded low-score/otherwise rejected candidates for offline threshold re-evaluation. Without outcomes for candidates below the run's threshold, T2 precision estimates are selected from only the signals that passed the original threshold.

[U] Counterfactual outcomes are not optional for any T2 selection or score-threshold comparison that claims to use the full candidate population. If the outcome convention is absent, the T2 selection step is blocked.

The convention must define all of the following under G-23:
- horizon start event and number/time of bars;
- source price series and bid/ask side;
- hypothetical entry reference and whether spread/slippage/commission are applied;
- MFE/MAE window and price-side convention;
- hypothetical exit rule and R denominator;
- censoring at split boundary, dataset end, missing bars, market closure or unresolved assumptions;
- which signals are structurally executable candidates versus blocked by basket state, opposite basket, cooldown or daily limits;
- computation owner (offline Python using exported bars, or a passive EA outcome monitor).

**Do not pool all counterfactuals as if independently executable.** A signal rejected because BASKET_ACTIVE or OPPOSITE_BASKET may have a hypothetical price path but could not have been executed under the same live state. Store its eligibility classification and contemporaneous state. T2 precision aggregation must separate price-path potential outcomes from strategy-executable candidate outcomes. The exact weighting/exclusion rule remains OPEN under G-23.

Counterfactual records are never filled orders and never count toward OP/basket trade counts. Missing inputs produce NULL with a censor reason; no imputation.

## 4. Dataset split and holdout protection — O-03/O-09/CV-02/CV-03

Use a two-phase pre-run freeze to avoid circular manifest dependencies:

1. **history_inventory_manifest (pre-run):** record available symbol/source/date coverage, timezone, data quality and gaps that can be established without running the EA. Hash and freeze this inventory.
2. **split_manifest (pre-run):** freeze absolute IS/OOS/final-holdout timestamps, timezone and boundary convention against the inventory hash before the first EA trial.
3. **dataset_manifest (post-run):** record actual source run ids, actual observed intervals and per-run provenance. It references the frozen split; it does not decide or move the split boundaries.

The final holdout is expressed as absolute timestamps at freeze time. The “last three months” rule may be used to propose boundaries once, but must not shift when the dataset is extended.

All development, tuning and B3–B6 acceptance runs exclude the sealed holdout interval. The final candidate receives one separate holdout run. A holdout inspected for any decision is CONSUMED; later changes require a new untouched holdout. Development datasets must be labeled NOT_FOR_FINAL_SELECTION if they include a holdout or are missing split provenance.

Labels are assigned by signal decision time. Purge any basket/outcome whose forward horizon or open lifecycle crosses a split boundary. Embargo must be derived from the approved outcome horizon, INVALID-zone lock and maximum basket lifecycle. State carry-over (equity peak, DD tier, daily lock, zone lock, confirmation window, cooldown) must be handled by an explicit reset/warm-up/exclusion policy. Exact policy/duration remains OPEN under G-23/G-26.

## 5. Trial accounting — O-02/CV-07

- Every research candidate/pass is counted, including failed, interrupted, abandoned, discarded and unexported attempts where the optimizer exposes them.
- Do not derive n_trials from distinct param_hash values or successful ingested runs.
- A manual/registered sweep can create a trial record before each run.
- For MT5 Optimization, a parent optimization_job record must contain the declared search space, optimizer settings, date, tester mode and data split. Each generated pass must have a pass record with the full parameter vector, pass identity, result/status and disposition. Count all generated passes, including passes that were not exported as final candidate .set files.
- If the MT5 optimizer cannot expose and preserve the full pass set, it must not be used for final selection until G-27 is decided and the accounting mechanism is independently verified.
- Technical retries of the same registered execution link to the existing trial; a distinct hypothesis/configuration is a distinct trial.
- Ledger corrections append superseding records; they do not erase history.

## 6. Metric units and risk policy — O-04/O-08/CV-06

Report OP count and basket count separately. The independence unit for statistical claims is not assumed until G-12 is decided; OPs sharing one basket SL are not automatically independent.

No separate “research risk mode” is part of the current ADR-002. This protocol does not introduce a second risk behavior. Do not disable or override DD tiers for research without an approved amendment and owner decision G-24. If a normalized R metric is required, its numerator/denominator and treatment of risk multipliers must be derived from recorded facts under G-04/G-12; do not invent an R formula.

Report sample counts, profit factor, drawdown, R distribution, MAE/MFE, costs, exposure and split labels with explicit denominators. Any inferential method, bootstrap procedure, clustering, multi-test correction or threshold not approved in ADR-002/G-25 remains OPEN.

## 7. One compatibility key and run identity — O-05/O-12/O-14/CV-04/CV-05

A05 defines the proposed hash hierarchy. This protocol must reference that single definition; it must not maintain a different list of compatibility fields.

At dataset level, only fields required to be uniform across every included run belong in the dataset header. Per-run param_hash, run_fingerprint, test interval, tester mode, run_key and individual provenance belong in a runs table/collection. A dataset may contain many param_hash values.

The compatibility key must cover the approved dimensions, including symbol specification, tester model/mode, history source/quality, spread and transaction-cost assumptions, account context, news-file SHA-256/source/version, fractal identity, risk-policy identity and schema interpretation as relevant to the metric. Reject UNSPECIFIED tester model for final candidate selection.

A deterministic run_key is computed from canonical full parameters, compatibility identity and exact data interval/test mode. Ingest rejects duplicate run_key unless a separately registered hypothesis/configuration justifies it.

## 8. Research plan and post-hoc analysis — O-13

Freeze and hash an analysis plan before looking at candidate results. It lists primary metrics, selection rules, planned time/regime slices, neighbor tests, stress tests, inferential methods and acceptance criteria. Each new post-hoc slice, hypothesis, stress assumption or neighbor definition is registered as an additional research attempt before it supports a conclusion.

No new numeric stability percentage, bootstrap bound, stress multiplier, regime concentration cap or multiple-testing threshold is invented here. These remain G-25 OPEN and must be frozen before the relevant data are inspected.

## 9. Passive telemetry verification — CV-09

[U] Add a differential test using the same deterministic tester scenario with full telemetry and minimal telemetry. The ordered signal/basket/order decisions and state transitions must be identical. Telemetry row counts may differ. Look-ahead buffering used to calculate a counterfactual must not be read by strategy-decision modules.

## 10. O-series traceability

| Finding | Control | Remaining boundary |
|---|---|---|
| O-01 | Counterfactual outcome family and mandatory gate for T2 selection | G-23 convention and aggregation |
| O-02 | Trial ledger counts discarded/failed/pass attempts | MT5 optimizer pass capture G-27 |
| O-03 | Frozen absolute split and one-time holdout | access control and acceptance-period enforcement |
| O-04 | OP and basket counts reported separately | G-12 independence unit |
| O-05 | Single compatibility key | exact A05 schema and final tester model |
| O-06 | Freeze/classify/hash every behavior constant | OPEN constants prevent final hash/selection |
| O-07 | Predeclare neighbor/stability method | G-25 |
| O-08 | No invented research-risk mode; explicit metric denominator | G-04/G-12/G-24/G-25 |
| O-09 | Signal-time labels, purge/embargo and state policy | G-23/G-26 |
| O-10 | Record base/stressed costs separately | G-25; no stress value selected |
| O-11 | Version regime descriptors and predeclare slices | G-25 |
| O-12 | News-file hash/source/version in provenance | implementation in B0/B7 |
| O-13 | Frozen analysis plan and ledger registration | post-hoc slices counted as trials |
| O-14 | Deterministic run_key and duplicate rejection | A05 canonical hierarchy |

## 11. Selection boundary

Any result missing required provenance, frozen split, full trial accounting, counterfactual convention required for T2, or approved metric denominator is NOT_ELIGIBLE_FOR_SELECTION. No conclusion in this protocol constitutes a claim that the current EA data is statistically valid or free of overfitting.