# Dataset Manifest Specification

**Status:** Proposed subordinate specification.  
**Normative source:** ADR-002 §§7–8, including the G-22 identity hierarchy incorporated into §8.4. A05 is the decision record.  
**Findings:** O-03/O-05/O-09/O-12/O-14; CV-02 through CV-05.

## 1. Purpose

Bind raw MT5 exports to origin, configuration, market assumptions and a predeclared chronological split. Avoid incompatible pooling and avoid adjusting the split after candidate results are known.

## 2. Two-phase pre-run freeze and post-run manifest — CV-02

### 2.1 history_inventory_manifest (pre-run)

Created before EA runs. It records only data availability facts:
- inventory_version and inventory_id;
- symbols/timeframes and source identity;
- earliest/latest available timestamps and timezone;
- expected coverage, known gaps and quality notes;
- price/tick data availability and source provenance;
- creation timestamp and inventory checksum.

It must not depend on future EA run_ids, candidate outcomes or a post-run dataset manifest.

### 2.2 split_manifest (pre-run)

Created and frozen before the first candidate trial. It references the frozen history_inventory_manifest checksum and records:
- dataset research scope and symbol/timeframe scope;
- timezone and boundary convention;
- absolute IS/OOS/final-holdout start/end timestamps;
- maximum outcome horizon policy and planned purge/embargo rule;
- state reset/warm-up/exclusion policy;
- data-availability exclusions and reasons;
- creation timestamp, author/approver, split checksum;
- status DRAFT, FROZEN or CONSUMED.

Boundaries are absolute once frozen. “Last three months” may be used to calculate candidate dates once, but later dataset expansion cannot move the frozen holdout window.

### 2.3 dataset_manifest (post-run)

Created after raw MT5 runs exist. It records actual included run IDs and actual observed intervals. It references, but does not define, the frozen split_manifest. Required fields:
- manifest_version, dataset_id, created_at_utc;
- history_inventory_manifest_id/checksum;
- split_manifest_id/checksum;
- source_run_ids;
- actual covered interval and observed first/last tick;
- pipeline version and schema versions;
- validation results and exclusions.

## 3. Dataset header versus per-run records — CV-05

A dataset can contain many parameter runs. Therefore:
- Dataset header stores only values required to be uniform across the dataset (e.g. symbol scope, split identity, shared source identity where applicable).
- A runs collection contains one record per source run with its own param_hash, run_fingerprint, run_key, EA version/build, fractal version, symbol spec, tester model/modes, actual interval, account/cost assumptions, news identity and quality/completion data.
- logic_hash/constants_hash may be required to be identical for one strategy-selection cohort; if they differ, partition into separate cohorts rather than storing one misleading value at dataset level.

## 4. Compatibility key — CV-04

The authoritative approved dimension list is in ADR-002 §8.4 and is recorded in A05 §3. This document must not duplicate or silently alter it. In summary, compatibility considers symbol specification, tester model/mode, history source/quality, spread and transaction costs, account context, news file identity, risk-policy identity, fractal identity and schema interpretation as required by the metric.

EA patch version is retained in run_fingerprint/provenance. A patch-only log change does not automatically create an incompatible strategy cohort if logic_hash and schema interpretation remain compatible. G-22 approved this identity principle on 2026-12-20; any new compatibility dimension or change to the approved list requires an ADR amendment.

## 5. Split boundary and state policy — CV-03/CV-09

Records are assigned to a split by signal decision timestamp. Any basket or forward outcome crossing a split boundary is purged from that split's outcome metrics unless an owner-approved policy defines otherwise.

Development and B3–B6 acceptance runs must exclude the absolute final holdout interval. The final candidate uses one separate holdout run. A dataset that includes holdout rows during development is marked NOT_FOR_FINAL_SELECTION.

Zones, confirmation windows, DD/peak equity, daily lock, cooldown and basket state must not leak silently across IS/OOS/holdout. The split manifest must state whether each state is reset, warmed up using excluded pre-window data, or excluded until valid. Embargo duration is derived from the approved maximum counterfactual horizon, invalid-zone lock and basket lifecycle. These durations remain OPEN under G-23/G-26.

## 6. Additional audit-required provenance fields

Capture, where applicable:
- MT5 tester mode flags: optimization, forward and visual mode;
- exact tester model; reject UNSPECIFIED for final candidate selection;
- news file SHA-256, source and version;
- spread mode/float-spread status, commission, swap and slippage assumptions;
- initial deposit, leverage, account currency/type and contract size;
- deterministic run_key for each source run;
- actual first/last tick and completion/termination status, distinct from requested date range;
- regime feature definitions/version if regime reporting is used;
- risk-policy identity only for an approved policy; do not create an unapproved research-risk mode.

Fields that cannot be established must be explicitly null/UNKNOWN with a reason; do not infer them from filenames or current broker settings.

## 7. Duplicate-run identity

Use the approved ADR-002 §8.4 hierarchy. run_key is versioned and deterministic over canonical full parameter values, compatibility identity, exact data interval and test mode. Ingest rejects duplicate run_key by default. A technical retry links to the original registered trial; a separate research hypothesis/configuration receives a separate trial record.

## 8. Validation

Ingest must reject:
- missing required provenance without explicit UNKNOWN reason;
- split boundaries not frozen before trial execution;
- actual dataset interval that violates frozen inventory/split scope;
- overlapping or non-chronological split intervals;
- forward labels crossing boundaries without approved purge/embargo;
- mixed incompatible logic/constants identities;
- source run IDs absent from raw data;
- manifest checksum mismatch;
- duplicate run_key without approved retry/duplicate handling;
- development or acceptance data containing the sealed holdout interval.