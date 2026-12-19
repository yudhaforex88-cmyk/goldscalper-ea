# ADR-002-A05 — Hash identity and provenance semantics

**Status:** Proposed amendment — not normative until owner approval and incorporation.  
**Date:** 2026-12-20  
**Findings:** AR-06, BC-01 through BC-04, CV-04; D-01 through D-04.  
**Owner decision:** G-22 OPEN.

## 1. Current conflict

[V] ADR-002 §8.4 currently defines param_hash over optimized inputs plus constants_hash, ea_version and fractal_version.

[V] ADR-CODING-B0 separates parameter-vector identity from software/build identity. The two definitions conflict. Code and docs/param-hash.md currently implement the ADR's combined payload, so neither can be silently changed under this proposal.

## 2. Proposed identity hierarchy

[U] The following hierarchy avoids overloading one hash with different purposes:

| Identity | Proposed contents | Purpose |
|---|---|---|
| param_hash | Canonical full optimized parameter vector only | Identify the parameter set; identical vector yields identical hash regardless of EA patch version |
| constants_hash | Canonical manifest of all behavior-affecting locked constants, with explicit classification | Identify strategy constants |
| logic_hash | Digest of an explicit versioned manifest of strategy logic sources/contracts and relevant build inputs | Identify trading logic generation |
| run_fingerprint | Composite of param_hash, constants_hash, logic_hash, EA build/version, fractal version, schema versions and selected runtime provenance | Identify exact run configuration/build |
| compatibility_key | Canonical comparison dimensions (see §3) | Decide whether runs may be pooled for a stated metric |
| run_key | Composite of run_fingerprint, compatibility_key and exact data interval/test mode | Reject duplicate runs and identify one run execution |

Exact canonical serialization, included files and field ordering must be fixed in a versioned machine-readable manifest before implementation.

## 3. Proposed single compatibility key

[U] Define the compatibility key once in the dataset manifest specification and have all other docs reference it. Proposed dimensions:
1. symbol and symbol-specification fingerprint (digits, point, tick size/value, contract size, volume rules);
2. tester model, optimization/forward/visual flags and execution mode;
3. history source, actual data coverage, quality/gaps and tick/bar source;
4. spread mode/assumption, commission, swap and slippage assumptions;
5. account currency/type, initial deposit, leverage and relevant margin configuration;
6. news-file SHA-256, source and version;
7. risk-policy identity and any approved mode affecting trading/risk behavior;
8. fractal/indicator identity and CSV schema interpretation where required by the metric.

EA patch version should be retained in run_fingerprint/provenance. A patch that changes only logging/schema should not automatically make behavior-invariant runs incompatible; a logic change must change logic_hash. Final pooling policy requires owner approval because it changes ADR-002 §8.4 meaning.

## 4. Precision policy — BC-01

[I] The “exact text the user typed” option is not reproducible from MQL5 input double, because the EA receives a binary floating-point value rather than the original decimal string.

[U] Preferred engineering candidate: fixed per-parameter scale factors and integer-scaled canonical values. Python rejects .set values with excess precision; MQL5 rejects values that do not map exactly to the approved integer scale under the approved comparison rule. The scales, tolerance and rejection behavior must be fixed for every parameter before adoption. This proposal does not choose the scales or tolerance.

G-22 remains OPEN. Do not implement silent two-decimal rounding or accept values that collapse to the same canonical integer without explicit rejection.

## 5. Provisional constants fingerprint — BC-02

[U] When constants are not all approved, an implementation may emit a PROVISIONAL constants identity only for provenance/debugging. It must not be treated as the completed strategy constants hash and must be barred from optimization selection, comparative pooling, and final candidate claims.

A completeness check must classify every GS_* constant as either behavior-affecting or telemetry/build-only. Every behavior-affecting constant must map to an approved ADR decision; telemetry/build-only constants must be explicitly listed and excluded from the behavior hash unless separately approved.

## 6. Acceptance and approval

- Hash vectors cover exact canonical payload, adjacent precision values, invalid/excess precision, missing keys, constants changes, logic-manifest changes and version-only changes.
- Tests prove the compatibility-key serialization is identical in Python and MQL5.
- CI fails if a behavior-affecting GS_* value is unclassified or not linked to ADR.
- No hash contract change is implemented until G-22 is decided and ADR-002 §8.4 is amended.