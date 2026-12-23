# Parameter hash contract

**Normative contract:** ADR-002 §8.4 and ADR-002-A07.  
**Implementation status (2026-12-22):** Python and MQL5 source migrated to V2 on `build/g22-scaled-param-hash`. GitHub Actions CI passed on PR HEAD `722a8d7bb4af820702173bac4965e914d2f37a5805133fbe2704dc895c721a04` (Python syntax, MQL5 include dependency lint, and 42 pytest cases). Owner-supplied MetaEditor evidence records successful compilation of `GoldScalper.mq5` and `ParamHashParity.mq5` (0 errors/0 warnings each), and MT5 runtime parity PASS for all five V2 vectors plus the ULP checks exercised by the script. CI does not compile MQL5; MT5 evidence is separately supplied by the Owner and is not an independent reproduction.  
**Legacy:** GS-PARAM-HASH-V1 is historical evidence only.

## GS-PARAM-HASH-V2

The parameter hash is SHA-256 over a UTF-8, LF-delimited payload with a final LF. The first line is GS-PARAM-HASH-V2. The remaining lines contain exactly the 11 optimized inputs in this order:

| Canonical key | MT5 input | Scale |
|---|---|---:|
| FractalLeftH1 | InpFractalLeftH1 | 1 |
| FractalRightH1 | InpFractalRightH1 | 1 |
| FractalLeftM5 | InpFractalLeftM5 | 1 |
| FractalRightM5 | InpFractalRightM5 | 1 |
| MinSwingH1Atr | InpMinSwingH1Atr | 10 |
| MinSwingM5Atr | InpMinSwingM5Atr | 100 |
| BreakBufferAtr | InpBreakBufferAtr | 100 |
| ScoreThreshold | InpScoreThreshold | 1 |
| MinRR | InpMinRR | 10 |
| SLBufferAtr | InpSLBufferAtr | 100 |
| NewsSLFactor | InpNewsSLFactor | 10 |

Integer values are serialized as integers. Double values are multiplied by their scale, validated using the one-ULP binary64 rule in A07, and serialized as the resulting integer. No decimal rounding or fixed epsilon is allowed.

The payload includes no constants_hash, ea_version, fractal_version, InpHistorySource, or InpTesterModel. These values belong to constants/build/run provenance, not parameter identity.

The single source for the V2 version, scale macros, five shared input vectors, and expected hashes is src/MQL5/Include/GoldScalper/Config/ParamHashContract.mqh. MQL5 includes this contract directly; Python loads its macros and vectors at runtime for the same canonicalization and tests. Do not maintain separate scale or golden-vector copies.

## Binary64 rule

MQL5 computes scaled = value × scale and compares the unsigned 64-bit IEEE-754 bit patterns of scaled and MathRound(scaled). The absolute ordered bit distance must be <= 1 ULP. Python parses the original token as Decimal, converts it to binary64, applies the same multiplication and bit-distance rule. Invalid/non-finite values, negative zero, fractional integer inputs, values outside the one-ULP window, and unsafe integer conversion are rejected. See ADR-002-A07 for full detail and test requirements.

## .set reader

The .set reader accepts the 11 optimized inputs and the two known provenance inputs InpHistorySource and InpTesterModel. The two provenance inputs are excluded from param_hash. Duplicate optimized keys, alias collisions, and unknown assignment keys are rejected. DEC-04 governs optimizer-grid validation only; off-grid values are preserved unchanged and are not rounded.

## Legacy V1 record

GS-PARAM-HASH-V1 included constants_hash, ea_version, and fractal_version and formatted all double values to two decimals. Its five expected hashes are not comparable with V2 and must not be used for new runs. Keep old V1 results labeled with their original hash version; do not silently relabel or migrate historical hashes.

## Remediation-head evidence boundary

The owner-supplied MetaEditor/MT5 results in the historical evidence record are bound only to the source files/build described in that record. They do not validate the later remediation HEAD or documentation-control branch. Any MQL5 source change requires fresh compile/parity evidence tied to the exact tested commit or file SHA-256 values.

## Fixtures and evidence

The five committed .set fixtures remain origin-unverified until genuine MT5 export provenance is supplied. Their use as deterministic parity inputs does not prove that they were exported by MT5. Python tests and the MQL5 parity script must use the same V2 canonical values and expected hashes. MetaEditor compile and MT5 runtime parity are separate evidence gates and cannot be inferred from CI.
