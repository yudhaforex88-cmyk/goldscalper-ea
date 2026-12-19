# Dataset Manifest Specification

**Status:** Proposed subordinate specification.  
**Normative source:** ADR-002 §§7–8.

## 1. Purpose

A dataset manifest binds raw MT5 exports to their origin, configuration, market assumptions, and predeclared chronological split. It prevents incompatible runs from being silently pooled and prevents split boundaries being adjusted after seeing results.

## 2. Required manifest fields

| Field | Meaning |
|---|---|
| manifest_version | Version of this manifest contract |
| dataset_id | Stable identifier for the assembled dataset |
| created_at_utc | Manifest creation timestamp |
| source_run_ids | Exact MT5 run IDs included |
| symbol / timeframe_scope | Instrument and timeframe coverage |
| date_start_utc / date_end_utc | Actual covered interval, not intended interval |
| timezone_policy | Source timezone and conversion rule |
| history_source | Broker/server/source identity and retrieval provenance |
| tester_model | MT5 tester modeling mode |
| spread_policy | Fixed/current/historical spread convention and value/source |
| commission_policy / swap_policy | Cost assumptions and source |
| symbol_spec_fingerprint | Digits, point, tick size/value, contract size, volume limits |
| account_context | Deposit, leverage, account currency/type, research risk mode |
| ea_version / fractal_version | Executed software identity |
| param_hash / logic_hash / constants_hash | Run configuration identities |
| csv_schema_versions | Version per CSV family |
| pipeline_version | Ingest/evaluation code identity |
| history_quality | Assessed gaps, missing periods and quality notes |
| split_manifest | Frozen split reference and checksum |

Fields that cannot be established must be explicitly null/UNKNOWN with a reason; do not infer them from a filename or current broker settings.

## 3. Split manifest

The split definition is a separate immutable artifact referenced by checksum. It records:
- dataset_id and source manifest checksum;
- timezone and chronological boundary convention;
- IS, OOS and final holdout start/end timestamps;
- the three-month final holdout interval required by ADR-002 §8.3;
- maximum forward-label horizon and corresponding purge/embargo intervals;
- date coverage exclusions and reasons;
- creation timestamp and author/approver;
- status: DRAFT before tuning, FROZEN before first candidate trial, CONSUMED if holdout is inspected for a decision.

No split boundary may be edited after status FROZEN. A change creates a new manifest version and invalidates prior claims that the new split was untouched.

## 4. Compatibility key

Runs may be pooled only when the required comparison dimensions are compatible: symbol specification, tester model, history source/quality, spread and transaction-cost assumptions, account context/research risk mode, EA/logic/constants identity, fractal identity, and schema interpretation. If any dimension differs, either separate the dataset or document and pre-approve a justified normalization. Never normalize away logic_hash/constants_hash differences.

## 5. Validation

Ingest must reject:
- missing required provenance without an explicit UNKNOWN reason;
- overlapping or non-chronological split intervals;
- holdout boundaries not frozen before trial execution;
- forward labels crossing split boundaries without purge/embargo;
- mixed incompatible logic/constants identities;
- source run IDs absent from raw data;
- manifest checksum mismatch.

The exact checksum algorithm and serialization must be versioned by the implementation. This document does not prescribe unapproved statistical thresholds.

## 6. Additional audit-required provenance fields

The manifest must also capture, where applicable:

- MT5 tester mode flags: optimization, forward and visual mode;
- exact tester model, rejecting `UNSPECIFIED` for final candidate selection;
- risk mode (including whether the run uses fixed-risk research mode or production risk tiers);
- news file SHA-256, source and version;
- spread mode/float-spread status, commission and slippage assumptions;
- initial deposit, leverage, account currency/type and contract size;
- deterministic `run_key` for each source run;
- actual first/last tick and completion/termination status, distinct from requested date range;
- regime feature definitions/version if regime-stratified reporting is used.

## 7. Split-boundary and state policy

Labels are assigned by the signal decision timestamp, not by the later basket close timestamp. Any basket whose outcome window or open lifecycle crosses a split boundary must be purged from the affected split's outcome metrics unless a pre-approved boundary policy explicitly defines otherwise. Zones, confirmation windows, daily equity peak/tier state and cooldown state must not leak silently across IS/OOS/holdout. The manifest must state whether each window is reset, warmed up using excluded data, or excluded until state is valid.

Embargo duration must be derived from the maximum forward outcome horizon, the INVALID-zone lock, and the maximum permitted basket lifecycle. Because some of those durations are not yet defined, the exact embargo remains OPEN and the dataset cannot be certified leakage-free until specified.

## 8. Duplicate-run identity

Define a versioned deterministic `run_key` over canonical full parameter values, the compatibility key and exact data interval. Ingest must reject duplicate run_key records by default to prevent duplicate samples. If a repeat is intentionally a distinct experiment (for example, changed hypothesis or tester configuration), it must have a separate registered trial and a compatibility identity that explains the difference. A technical retry of the same execution must be linked as a retry, not silently counted as new independent market evidence.
