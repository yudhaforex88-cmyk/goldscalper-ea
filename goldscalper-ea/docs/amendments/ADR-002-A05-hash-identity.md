# ADR-002-A05 — Hash identity and provenance semantics

**Status:** Approved and incorporated into ADR-002 §8.4 (2026-12-20).  
**Date:** 2026-12-20  
**Findings:** AR-06, BC-01 through BC-04, CV-04; D-01 through D-04.  
**Owner decision:** G-22 identity hierarchy and precision principle APPROVED (2026-12-20). Numeric scale and one-ULP comparison subdecision APPROVED separately by owner on 2026-12-21 in ADR-002-A07.

## 1. Current conflict

[V] ADR-002 §8.4 currently defines param_hash over optimized inputs plus constants_hash, ea_version and fractal_version.

[V] ADR-CODING-B0 separates parameter-vector identity from software/build identity. The two definitions conflict. Code and docs/param-hash.md currently implement the ADR's combined payload, so neither can be silently changed under this proposal.

## 2. Proposed identity hierarchy

[APPROVED] The following hierarchy is normative under ADR-002 §8.4 and avoids overloading one hash with different purposes:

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

[APPROVED] Define the compatibility key once in the dataset manifest specification and have all other docs reference it. The approved dimensions are:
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

[APPROVED PRINCIPLE] Use fixed per-parameter scale factors and integer-scaled canonical values. Python rejects .set values with excess precision; MQL5 rejects values that do not map exactly to the approved integer scale under the approved comparison rule. The actual scale for each parameter and the comparison tolerance remain OPEN until the complete parameter inventory is reviewed and approved. This approval does not select any numeric scale or tolerance.

G-22 is APPROVED for the identity hierarchy and scaled-integer/reject-excess-precision principle. Numeric per-parameter scales and comparison tolerance remain OPEN. Do not implement silent rounding or accept values that collapse to the same canonical integer without explicit rejection.

## 5. Provisional constants fingerprint — BC-02

[APPROVED] When constants are not all approved, an implementation may emit a PROVISIONAL constants identity only for provenance/debugging. It must not be treated as the completed strategy constants hash and must be barred from optimization selection, comparative pooling, and final candidate claims.

A completeness check must classify every GS_* constant as either behavior-affecting or telemetry/build-only. Every behavior-affecting constant must map to an approved ADR decision; telemetry/build-only constants must be explicitly listed and excluded from the behavior hash unless separately approved.

## 6. Acceptance and approval

- Hash vectors cover exact canonical payload, adjacent precision values, invalid/excess precision, missing keys, constants changes, logic-manifest changes and version-only changes.
- Tests prove the compatibility-key serialization is identical in Python and MQL5.
- CI fails if a behavior-affecting GS_* value is unclassified or not linked to ADR.
- The identity hierarchy and precision principle were approved and incorporated in ADR-002 §8.4. At A05 approval time, numeric scales and the separate coding plan remained prerequisites; the numeric hold points were subsequently resolved by owner approval in A07 and the G-22 implementation plan. Remaining B0 acceptance gates still apply.

## 7. Numeric parameter-scale decision superseded by A07

The previously OPEN numeric scale and comparison-rule items were resolved by owner approval on 2026-12-21. See ADR-002-A07 for the exact per-parameter scale table, GS-PARAM-HASH-V2 payload, and one-ULP IEEE-754 binary64 acceptance rule. A05 remains the record of the original identity hierarchy decision; A07 is normative for the later numeric subdecision. The locked parameter inventory v0.1 was not modified.
