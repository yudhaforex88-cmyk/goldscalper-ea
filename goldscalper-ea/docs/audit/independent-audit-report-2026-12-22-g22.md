# Remediation Addendum — Independent Review PR #5 / G-22

**Repository:** `yudhaforex88-cmyk/goldscalper-ea`  
**Review basis:** `REVIEW-PR5-G22-goldscalper-ea-2026-12-22.md`, 2026-12-22  
**Base HEAD:** `0a106600fda8db9b732e8791bcb1e273c1105f796b5267f8a2902cb8f09d1485`  
**Remediation branch:** `fix/g22-independent-review-remediation`  
**Status:** source/document draft; not independent re-review or merge approval.

## Findings disposition

| Finding | Remediation | Status |
|---|---|---|
| F-01 | Slow complete MT5 optimization on seven double inputs; capture each pass using `%.17g` and canonicalization result | OPEN — owner Strategy Tester required |
| F-02 | Add `param_hash_version` to both CSVs and increment G0 schema to 1.1 | Source draft implemented; MT5 validation pending |
| F-03 | Hash `Utils.mqh`, `ParamHashContract.mqh`, `Constants.mqh`; verify terminal include link and rerun compile/parity | OPEN — owner Windows/MT5 evidence required |
| F-04 | `OnDeinit` guard for unsuccessful initialization | Source draft implemented; runtime check pending |
| F-05 | Strict ASCII numeric syntax and MQL5 int32 validation | Python draft implemented; tests pending |
| F-06 | README/CHANGELOG V2 alignment | Documentation draft implemented |
| F-07 | This addendum is current disposition; earlier report retained as historical snapshot | Drafted |
| F-08 | Lexical, int32, signed-64 overflow, provenance tests | Test draft implemented; CI pending |
| F-09 | Explicit post-binary64 meaning of excess precision | A07 clarification drafted |

## F-01 optimizer experiment

Do not relax one-ULP acceptance based on a Python simulation. MT5 optimizer value-generation behavior is not established. Run a slow complete optimization for all seven optimized double inputs and capture each pass input with `StringFormat("%.17g", value)`, canonicalization outcome, and rejected pass/parameter. Any rejection requires an explicit Owner decision and A07 amendment.

## F-03 source binding

New evidence must include SHA-256 for `Core/Utils.mqh`, `Config/ParamHashContract.mqh`, and `Config/Constants.mqh`; verify terminal `MQL5\Include\GoldScalper` resolves to the intended repository include directory rather than stale copied files. Compile EA and parity script and rerun parity after all source edits.

## Merge gates

1. Owner MetaEditor compile for updated EA and parity script.
2. Owner MT5 failed-init check and validation of both CSV schemas.
3. Slow complete optimizer experiment for the seven double inputs.
4. Include-link target and exact source hash evidence.
5. Python CI pass on exact remediation HEAD.
6. Independent reviewer re-review of exact new HEAD.

PR #5 remains Draft. G-22 acceptance does not approve strategy completeness, backtest validity, demo/live readiness, or any trading behavior. The EA remains B0 SKELETON.
