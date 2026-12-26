# Legacy B0 Parameter Hash — GS-PARAM-HASH-V1

> **Status: LEGACY IMPLEMENTATION RECORD — NOT THE APPROVED G-22 CONTRACT.** G-22 was approved and incorporated into ADR-002 §8.4 on 2026-12-20. The current B0 code still uses this older combined payload. Do not treat it as the future normative definition or change production code until a separate implementation plan is approved.

## Contract

The existing B0 implementation's GS-PARAM-HASH-V1 is SHA-256 over a UTF-8 canonical payload. The payload is line-oriented, uses LF (
) including a final LF, and is independent of .set file row order and locale.

Canonical parameter order and decimal precision:

| Canonical key | MT5 input | Format |
|---|---|---:|
| FractalLeftH1 | InpFractalLeftH1 | integer |
| FractalRightH1 | InpFractalRightH1 | integer |
| FractalLeftM5 | InpFractalLeftM5 | integer |
| FractalRightM5 | InpFractalRightM5 | integer |
| MinSwingH1Atr | InpMinSwingH1Atr | 2 decimals |
| MinSwingM5Atr | InpMinSwingM5Atr | 2 decimals |
| BreakBufferAtr | InpBreakBufferAtr | 2 decimals |
| ScoreThreshold | InpScoreThreshold | integer |
| MinRR | InpMinRR | 2 decimals |
| SLBufferAtr | InpSLBufferAtr | 2 decimals |
| NewsSLFactor | InpNewsSLFactor | 2 decimals |

The legacy payload ends with constants_hash, ea_version, and fractal_version, in that order. Each item is key=value followed by LF. The exact prefix is GS-PARAM-HASH-V1. This membership conflicts with approved G-22, under which param_hash contains only the canonical optimized parameter vector.

The current MQL5 and Python implementations use this legacy ordering and two-decimal formatting for all double inputs. That behavior is documented for reproducibility only. The future serializer must implement ADR-002 §8.4 and the approved parameter-scale table; it must use a new hash format version and matching MQL5/Python test vectors.

The current B0 logic fingerprint is SHA-256 of the versioned logic-contract identifier in Constants.mqh, not a binary hash of source files. Bump that identifier whenever the approved trading logic contract changes; this prevents datasets from different approved logic generations from being mixed. The constants fingerprint is SHA-256 of the canonical locked-constants manifest in the same file.

## Golden fixtures

Five .set fixtures live in tests/fixtures/param_hash/. Python tests assert their SHA-256 values and verify order independence, provenance sensitivity, and missing-key rejection. MQL5/Scripts/GoldScalper/Tests/ParamHashParity.mq5 runs the same five vectors inside MT5.

CONST_V1, EA version 0.1.0-b0, and fractal version PF-0.1.0 are fixed fixture provenance values. Production runs use the computed constants hash and actual version identifiers.


## Status against ADR-002-A05

The contract above records the current implementation/provenance behavior. The A05 identity separation is approved and incorporated into ADR-002 §8.4. The 11-field optimized parameter vector is the sole member of param_hash. Numeric per-parameter scales and comparison tolerance remain OPEN pending review of docs/parameter-inventory.md. Do not mix outputs produced under different hash-format versions. The current B0 fixture provenance CONST_V1 is not evidence of production constants parity.
