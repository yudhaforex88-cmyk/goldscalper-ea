# Canonical Parameter Hash — B0

## Contract

GS-PARAM-HASH-V1 is SHA-256 over a UTF-8 canonical payload. The payload is line-oriented, uses LF (\n) including a final LF, and is independent of .set file row order and locale.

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

The payload ends with constants_hash, ea_version, and fractal_version, in that order. Each item is key=value followed by LF. The exact prefix is GS-PARAM-HASH-V1.

The MQL5 and Python implementations must use this same ordering, fixed decimal precision, UTF-8 encoding, and SHA-256. A change to this contract requires an ADR amendment and a new hash format version.\n\nThe current B0 logic fingerprint is SHA-256 of the versioned logic-contract identifier in Constants.mqh, not a binary hash of source files. Bump that identifier whenever the approved trading logic contract changes; this prevents datasets from different approved logic generations from being mixed. The constants fingerprint is SHA-256 of the canonical locked-constants manifest in the same file.

## Golden fixtures

Five .set fixtures live in tests/fixtures/param_hash/. Python tests assert their SHA-256 values and verify order independence, provenance sensitivity, and missing-key rejection. MQL5/Scripts/GoldScalper/Tests/ParamHashParity.mq5 runs the same five vectors inside MT5.

CONST_V1, EA version 0.1.0-b0, and fractal version PF-0.1.0 are fixed fixture provenance values. Production runs use the computed constants hash and actual version identifiers.
