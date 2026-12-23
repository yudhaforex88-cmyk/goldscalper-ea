# Owner-Supplied MT5 Compile and G-22 Parity Evidence — 2026-12-22

**Repository:** `yudhaforex88-cmyk/goldscalper-ea`  
**Branch:** `build/g22-scaled-param-hash`  
**Source HEAD before this evidence update:** `b9f89cbe4e120ed713feeabd9cfa6804e00cad4e3e16adc29cfaf526ef127bcf`  
**G-22 source baseline:** `925f910f09dc2ee178418d7e03ffd75cca1adcca044f52fb58c4e63ea4b85348`  
**Evidence date:** 2026-12-22  
**Evidence source:** owner-supplied PowerShell output, MetaEditor compile output, and MT5 Experts/Journal output in the development conversation.  
**Evidence handling:** this document records the supplied results; it is not a raw binary log export or an independently reproduced test.

## 1. Source and repository provenance

The owner ran:

```powershell
git diff --name-status 925f910f09dc2ee178418d7e03ffd75cca1adcca044f52fb58c4e63ea4b85348 HEAD -- goldscalper-ea/src/MQL5
```

The command returned no file changes. Thus, the MQL5 source tree is unchanged between the G-22 baseline and the source HEAD recorded above.

The owner also verified the terminal-side symbolic links and compared SHA-256 hashes of linked files against repository files. Both pairs matched:

| Source file | SHA-256 |
|---|---|
| `src/MQL5/Experts/GoldScalper/GoldScalper.mq5` | `2693A3C65B60B9D2E7A1F852D9ACFAD3B623744AD4FB4E15C3550AA112A73BA2` |
| `src/MQL5/Indicators/GoldScalper/PivotFractal.mq5` | `227FDDA2B1E9C6BFA6031EEB8BD4C7204950DEC44E0E2DCBB6C989BC67365ADE` |
| `src/MQL5/Scripts/GoldScalper/Tests/ParamHashParity.mq5` | `51BA8F71CC29C048C2DBAEF2C6E46CE0C7F318D12E12F923E0F62A36E81B7D55` |

The linked EA and indicator files were confirmed to be in SymbolicLink directories targeting the corresponding repository source directories. The parity script was opened directly from the repository source path for compilation.

## 2. Build environment

| Component | Reported version |
|---|---|
| MetaEditor executable | `C:\Program Files\MetaTrader 5 EXNESS\metaeditor64.exe` |
| MetaEditor FileVersion / ProductVersion | `5.0.0.6410` |
| MT5 terminal executable | `C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe` |
| MT5 FileVersion / ProductVersion | `5.0.0.6410` |
| Compiler CPU report | `AVX2 + FMA3` |

The operating-system build was not recorded.

## 3. MetaEditor compile results

The owner compiled both sources in MetaEditor:

| Source | Result | Elapsed | Compiler CPU |
|---|---|---:|---|
| `ParamHashParity.mq5` | 0 errors, 0 warnings | 784 ms | AVX2 + FMA3 |
| `GoldScalper.mq5` | 0 errors, 0 warnings | 1017 ms | AVX2 + FMA3 |

Both compile blocks reported `code generated`.

## 4. MT5 runtime parity results

The MT5 Experts log at **2026-12-22 10:49:46.351** records the following results from `ParamHashParity (XAUUSDm,M5)`:

| Vector | Runtime result |
|---:|---|
| 1 | PASS — `555dfe0d0caafbfd2cb033a91c491349b2517cf7ec97a46a91971663368ba9c0` |
| 2 | PASS — `0f89c29664b88d84bae0c0e7334e4a5bbaf9dc9028e38ed684de9ddaf00b32f7` |
| 3 | PASS — `cbf8ab266adccefbb6b426098d31e34cf52f7cfea0f396f456ab14e7463b0ccc` |
| 4 | PASS — `61b5644b4e62e28668c25a8032615f459ad87def481ee39405fcf6a89a9d0e8e` |
| 5 | PASS — `757560bf6e583eba8d736f7f010e5fdc8a6cd63317c5d5b8f73af949f5d986a1` |

The script printed:

```text
PASS: all 5 V2 SHA-256 vectors and ULP boundaries matched Python.
```

The MT5 Journal also records:
- `ParamHashParity` loaded successfully and was subsequently removed.
- `GoldScalper` loaded successfully.
- At **2026-12-22 10:50:12.626**, `GoldScalper B0 initialized` with `param_hash=0f89c29664b88d84bae0c0e7334e4a5bbaf9dc9028e38ed684de9ddaf00b32f7`.

The EA initialization hash matches vector 2.

## 5. Audit disposition

The supplied evidence supports the following conclusions for the tested owner environment:

1. The repository MQL5 source tree had no changes between the G-22 baseline and the recorded source HEAD.
2. The linked EA and indicator source files matched the repository files by SHA-256.
3. MetaEditor and MT5 terminal versions were both identified as 5.0.0.6410.
4. `GoldScalper.mq5` and `ParamHashParity.mq5` compiled with zero errors and zero warnings.
5. All five V2 runtime hash vectors matched the expected Python results.
6. The parity script reported that all ULP boundary checks matched Python.
7. GoldScalper B0 loaded and initialized, reporting the vector-2 parameter hash.

**G-22 compile/runtime parity and source traceability evidence is therefore recorded as PASS for this owner-supplied test run.**

## 6. Scope limitations

This evidence does not establish:
- strategy completeness or correctness;
- Strategy Tester backtest or forward-test performance;
- broker execution behavior, slippage, spread robustness, or live-trading readiness;
- independent third-party reproduction of the owner-supplied test.

The result is an owner-supplied build/runtime evidence record. It must not be represented as an independent audit sign-off or as approval for live trading.
