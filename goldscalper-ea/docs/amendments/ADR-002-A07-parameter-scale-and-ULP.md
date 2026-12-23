# ADR-002-A07 — Parameter scales and binary64 canonicalization

**Status:** Owner-approved; normative text incorporated into ADR-002 §8.4  
**Approval:** Explicit owner approval in conversation, 2026-12-21  
**Date:** 2026-12-21  
**Supersedes:** OPEN scale/tolerance items in ADR-002-A05 §4 and G-22 register note  
**Scope:** Parameter-vector identity only. No strategy values or trading behavior change.

## 1. Decision

The 11 optimized inputs are canonicalized as signed integer values after applying a fixed per-parameter scale. Integer inputs use scale 1. Double inputs use the scales below. The canonical hash format is GS-PARAM-HASH-V2.

| Canonical key | MT5 input | Runtime type | Scale |
|---|---|---:|---:|
| FractalLeftH1 | InpFractalLeftH1 | int | 1 |
| FractalRightH1 | InpFractalRightH1 | int | 1 |
| FractalLeftM5 | InpFractalLeftM5 | int | 1 |
| FractalRightM5 | InpFractalRightM5 | int | 1 |
| MinSwingH1Atr | InpMinSwingH1Atr | double | 10 |
| MinSwingM5Atr | InpMinSwingM5Atr | double | 100 |
| BreakBufferAtr | InpBreakBufferAtr | double | 100 |
| ScoreThreshold | InpScoreThreshold | int | 1 |
| MinRR | InpMinRR | double | 10 |
| SLBufferAtr | InpSLBufferAtr | double | 100 |
| NewsSLFactor | InpNewsSLFactor | double | 10 |

The table uses the candidate decimal precision already recorded in the locked parameter inventory. It does not change defaults, ranges, or optimizer steps. In particular, InpMinSwingM5Atr=0.25 maps to canonical integer 25 and remains valid as an off-grid .set value under DEC-04.

## 2. MQL5 binary64 acceptance rule

For each double input:
1. Reject a non-finite input.
2. Compute scaled = value × scale using IEEE-754 binary64.
3. Compute nearest = MathRound(scaled). Current optimized double inputs are non-negative.
4. Reinterpret scaled and nearest as unsigned 64-bit IEEE-754 bit patterns. Accept only when their ordered bit-pattern distance is at most **1 ULP**.
5. Convert nearest to the canonical integer only after distance and signed-64-bit bounds checks pass.

The one-ULP allowance compensates only for the final binary64 multiplication representation. It is not a decimal rounding rule, optimizer-step tolerance, or permission to collapse materially distinct parameter values. No decimal rounding is performed. Inputs more than one ULP from the scaled integer are rejected.

For current non-negative values, unsigned IEEE-754 bit patterns are monotonically ordered. Negative values and negative zero are rejected explicitly. Implementation must use a 64-bit union/reinterpretation helper and integer bit-distance comparison; it must not approximate ULP distance with a fixed epsilon or NormalizeDouble.

## 3. Python parity rule

Python reads the original .set token as Decimal, rejects invalid/non-finite values, converts it to binary64, applies the same scale multiplication, and applies the same one-ULP bit-distance rule using the IEEE-754 binary64 bit pattern. This models the value MT5 supplies to MQL5 rather than retaining lexical decimal text as a separate identity.

Integer parameters must be exact integral values. All inputs must be finite and safely representable in the canonical signed-64-bit integer. The implementation must reject values outside the one-ULP acceptance window; it must never round an invalid value into acceptance.

## 4. Canonical payload

The payload is UTF-8, LF-delimited, and ends with LF. It contains the version header followed by exactly 11 key/value lines in the order below. Double values are serialized as scaled integers.

    GS-PARAM-HASH-V2
    FractalLeftH1=<integer>
    FractalRightH1=<integer>
    FractalLeftM5=<integer>
    FractalRightM5=<integer>
    MinSwingH1Atr=<scaled-integer>
    MinSwingM5Atr=<scaled-integer>
    BreakBufferAtr=<scaled-integer>
    ScoreThreshold=<integer>
    MinRR=<scaled-integer>
    SLBufferAtr=<scaled-integer>
    NewsSLFactor=<scaled-integer>

Only these 11 fields are included. constants_hash, ea_version, fractal_version, InpHistorySource, and InpTesterModel are excluded from param_hash and remain in their respective constants/build/run provenance identities. Previous GS-PARAM-HASH-V1 vectors are legacy evidence and must not be compared to V2 hashes.

## 5. Required parity and rejection tests

- Shared input vectors and scales are defined once in ParamHashContract.mqh; Python parses that header and the MQL5 code includes it directly.
- Shared input vectors produce byte-identical canonical payloads and SHA-256 hashes in Python and MQL5.
- Include all five existing fixtures, including the off-grid 0.25 value.
- Test scaled binary64 results exactly integral, exactly one ULP from integer, and more than one ULP away.
- Reject non-finite values, negative zero, missing fields, fractional integer parameters, and signed-64-bit overflow.
- Verify .set line-order independence while canonical output order remains fixed.
- Verify changes to constants/build/provenance do not change param_hash.
- The five committed .set files are not represented as genuine MT5 exports until their origin is independently verified. Hash-vector parity and genuine-export provenance are separate acceptance gates.

## 6. Non-goals and safeguards

- No change to strategy defaults, parameter ranges, optimizer steps, or locked parameter inventory v0.1.
- No rounding of off-grid .set values. DEC-04 remains in force: optimizer step applies only to optimizer-grid generation/validation.
- Preserve DEC-06 allowlist: 11 optimized parameters plus InpHistorySource and InpTesterModel; other assignment keys remain rejected.
- No inclusion of non-optimized parameters in param_hash.
- No claim of MetaEditor compilation or MT5 runtime parity without evidence from the owner's MT5 environment.

## 7. Traceability

This amendment resolves the numeric scale and comparison-rule hold points left OPEN by G-22 / ADR-002-A05. The locked parameter inventory remains an immutable baseline snapshot; this amendment is the separate owner-approved scale decision.
