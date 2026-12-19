# Trial Ledger Specification

**Status:** Proposed subordinate specification.  
**Normative source:** ADR-002 §8.3 and approved evaluation protocol.

## 1. Purpose

The trial ledger is the authoritative accounting of research attempts. It prevents survivorship bias and undercounting when candidates are discarded, interrupted, rerun, or share identical parameter hashes.

## 2. One row per attempted candidate

Required fields:
- `trial_id` (unique immutable id);
- `parent_trial_id` (nullable);
- `hypothesis_id` and short pre-run hypothesis;
- `registered_at_utc`, `started_at_utc`, `ended_at_utc`;
- `candidate_label` and parameter diff;
- `ea_version`, `param_hash`, `logic_hash`, `constants_hash`, `fractal_version`;
- `dataset_id`, `split_manifest_id`, `pipeline_version`;
- source `run_ids`;
- status: REGISTERED, RUNNING, COMPLETED, FAILED, INTERRUPTED, ABANDONED;
- disposition: RETAINED, DISCARDED, SELECTED, NOT_EVALUABLE;
- reason and linked report.

## 3. Counting rules

- Register a trial before execution.
- Every attempted candidate is counted once, including failed, interrupted, abandoned and discarded candidates.
- A candidate with the same parameter hash can still be a separate trial if it represents a distinct hypothesis, code/data context, or separately initiated research attempt. Link related trials; do not collapse them.
- Repeated technical retries of the same registered execution may be represented as child run attempts under the same trial, provided the hypothesis and candidate are unchanged and the retry policy is recorded.
- Never derive `n_trials` from distinct `param_hash` values or successful runs alone.
- Corrections are append-only: supersede a record with a linked correction; do not erase history.

## 4. Selection and holdout

The trial record must reference a split manifest frozen before the trial. No trial may use final holdout metrics for tuning or ranking before the one final candidate is selected. If holdout is inspected to change the candidate or rules, mark the split CONSUMED and require a new untouched holdout for a future final evaluation.

## 5. Audit queries

The pipeline must be able to report:
- total registered and attempted trials;
- counts by status and disposition;
- candidates by hypothesis, parameter hash, logic/constants identity and dataset;
- failed/discarded candidates and reasons;
- selected candidate and the complete set of alternatives;
- any trial started before split freeze or referencing a consumed holdout.

A missing ledger entry makes the associated experiment ineligible for final comparative claims.
