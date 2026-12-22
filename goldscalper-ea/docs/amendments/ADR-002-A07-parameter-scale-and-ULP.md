# ADR-002-A07 — Parameter scales and binary64 canonicalization

**Status:** Owner-approved; clarification recorded 2026-12-22  
**Original approval:** Explicit owner approval, 2026-12-21  
**Scope:** Parameter-vector identity only; no strategy behavior changes.

## 1. Approved scales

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

Defaults, ranges, and optimizer steps do not change. Off-grid `.set` values remain preserved.

## 2. Binary64 rule for double inputs

Convert the runtime value to IEEE-754 binary64, multiply by the approved scale in binary64, and compare with the nearest integer using ordered binary64 bit-pattern distance. Distance 0 or 1 ULP is accepted; greater than 1 ULP is rejected. No decimal rounding, optimizer-grid rounding, fixed epsilon, or `NormalizeDouble` is permitted. Negative, negative-zero, non-finite, and signed-64 canonical overflow values are rejected.

**“Excess precision” is not a lexical digit-count rule.** It is evaluated only after conversion to binary64 and scaling. Tokens that produce the same binary64 runtime value are equivalent under this rule, after strict ASCII numeric syntax validation.

## 3. Python integer input rule

Integer optimized inputs must use strict ASCII integer syntax and fit the MQL5 signed 32-bit `int` range. Python underscores and Unicode digit lookalikes are invalid. Canonical output remains integer and is subject to the signed-64 canonical contract.

## 4. Payload and provenance

The UTF-8/LF payload has a trailing LF and exactly 11 optimized fields in canonical order following `GS-PARAM-HASH-V2`. `constants_hash`, software versions, `InpHistorySource`, and `InpTesterModel` remain excluded from `param_hash`.

## 5. Required tests

- Five shared golden vectors, including off-grid 0.25.
- Exact and one-ULP acceptance; greater-than-one-ULP rejection.
- Non-finite, negative-zero, strict token grammar, missing key, fractional integer, int32 overflow, and signed-64 scaled overflow.
- Line-order independence and provenance invariance.
- MQL5/Python parity after source edits using owner MetaEditor/MT5 evidence.
