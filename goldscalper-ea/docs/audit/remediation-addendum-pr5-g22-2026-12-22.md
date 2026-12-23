# Remediation Addendum — Independent Review PR #5 / G-22

**Repository:** `yudhaforex88-cmyk/goldscalper-ea`  
**Review basis:** `REVIEW-PR5-G22-goldscalper-ea-2026-12-22.md`, supplied 2026-12-22  
**Base HEAD:** `0a106600fda8db9b732e8791bcb1e273c1105f796b5267f8a2902cb8f09d1485`  
**Remediation HEAD originally reviewed:** `16647cd1224dae958a181080a1bf40e30bcc214395e5f5063d6942ad4f1280b6`  
**Status:** historical remediation disposition; not an independent re-review or merge approval.

## Preservation and scope

The original dated audit report remains at `independent-audit-report-2026-12-22-g22.md`. The original owner-supplied MT5 compile/parity record remains at `evidence/MT5-G22-COMPILE-PARITY-2026-12-22.md`. This addendum supplements those records and must not replace or rewrite their historical contents.

No new MetaEditor or MT5 runtime validation is claimed for remediation HEAD `16647cd...`. The prior evidence is bound to its own source files/build as described in the restored evidence record and cannot be carried forward to changed MQL5 source.

## Findings disposition

| Finding | Required action / source disposition | Status at reviewed remediation HEAD |
|---|---|---|
| F-01 | Slow complete MT5 optimization for all **six** optimized double inputs: `InpMinSwingH1Atr`, `InpMinSwingM5Atr`, `InpBreakBufferAtr`, `InpMinRR`, `InpSLBufferAtr`, `InpNewsSLFactor`. Capture each pass using `StringFormat("%.17g", value)`, canonicalization outcome, and rejected pass/parameter. Do not relax one-ULP tolerance without explicit Owner approval and A07 update. | OPEN — Owner Strategy Tester evidence required |
| F-02 | Add `param_hash_version` to `config_snapshot.csv` and `run_manifest.csv`; G0 schema 1.1. | Source draft implemented; MT5 CSV runtime validation pending |
| F-03 | Verify terminal include link resolves to intended repository include directory; capture SHA-256 for `Core/Utils.mqh`, `Config/ParamHashContract.mqh`, and `Config/Constants.mqh`; compile EA and parity script; rerun parity. | OPEN — Owner Windows/MT5 evidence required |
| F-04 | Guard `OnDeinit` so failed initialization does not emit normal run manifest. | Source draft implemented; failed-init runtime validation pending |
| F-05 | Strict ASCII numeric-token grammar and MQL5 signed-int32 validation in Python parser. | Source draft implemented; exact-HEAD CI/test validation pending |
| F-06 | Align README and CHANGELOG with active V2 contract and historical V1 note. | Documentation draft implemented; review after branch synchronization |
| F-07 | Preserve original full audit report as a historical snapshot; put remediation disposition in this separate file. | Restoration recorded in this documentation branch; CI/review pending |
| F-08 | Regression tests for strict token syntax, int32 bounds, signed-64 scaled overflow, provenance invariance, and exact one-ULP boundaries. | Test draft implemented; exact-HEAD CI pending |
| F-09 | Clarify what “excess precision” means after strict token validation and binary64 conversion/scaling, rather than lexical digit count. | PROPOSED clarification only; not incorporated into ADR-002/A07 until Owner explicitly approves |

## F-01 parameter count basis

At the reviewed source baseline, `Inputs.mqh` defines six optimized `double` inputs and five optimized `int` inputs. The 11-field `ParamHashContract.mqh` matches that count. There is no seventh optimized double in the current source/contract. If a seventh input is intended, it must first be proposed, classified, approved by Owner, added to parameter inventory/decision record, and versioned through the hash contract; it must not be assumed by the optimizer experiment.

## Required acceptance gates

1. Owner MetaEditor compile for updated EA and parity script, recorded with exact source identity and tool build.
2. Owner MT5 failed-init check and validation of both G0 CSV headers/rows.
3. Slow complete optimizer experiment for the six optimized double inputs.
4. Include-link target and exact SHA-256 evidence for the three named files.
5. Python CI pass on exact remediation HEAD.
6. Independent reviewer re-review of the exact new remediation HEAD.

PR #5 and PR #6 must remain Draft until all mandatory gates are accepted. G-22 acceptance does not approve strategy completeness, backtest validity, forward performance, or demo/live readiness. The EA remains B0 SKELETON.
