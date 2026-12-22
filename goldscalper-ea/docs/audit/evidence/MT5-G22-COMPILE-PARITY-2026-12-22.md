# Owner-Supplied MT5 Compile and G-22 Parity Evidence — 2026-12-22

**Evidence source:** owner-uploaded `test EA.txt` (33 lines), supplied in the audit conversation on 2026-12-22.  
**Evidence timestamp in MT5 Journal:** 2026.12.22 08:12:50–08:13:03 (terminal-local display; timezone/build not stated in the supplied log).  
**Purpose:** record the compile and runtime evidence for GoldScalper B0 and G-22 parameter-hash parity.  
**Evidence handling:** this document transcribes the relevant results; it is not the original MetaEditor/terminal binary log artifact.

## 1. MetaEditor compile results

| Source | Result | Elapsed |
|---|---|---:|
| `GoldScalper.mq5` | 0 errors, 0 warnings | 956 ms |
| `ParamHashParity.mq5` | 0 errors, 0 warnings | 828 ms |

Both source compile blocks report `code generated`.

## 2. MT5 runtime parity results

The MT5 Journal records the following results from `ParamHashParity (XAUUSDm,H1)`:

| Vector | Runtime result |
|---:|---|
| 1 | PASS — `555dfe0d0caafbfd2cb033a91c491349b2517cf7ec97a46a91971663368ba9c0` |
| 2 | PASS — `0f89c29664b88d84bae0c0e7334e4a5bbaf9dc9028e38ed684de9ddaf00b32f7` |
| 3 | PASS — `cbf8ab266adccefbb6b426098d31e34cf52f7cfea0f396f456ab14e7463b0ccc` |
| 4 | PASS — `61b5644b4e62e28668c25a8032615f459ad87def481ee39405fcf6a89a9d0e8e` |
| 5 | PASS — `757560bf6e583eba8d736f7f010e5fdc8a6cd63317c5d5b8f73af949f5d986a1` |

The script printed:

`PASS: all 5 V2 SHA-256 vectors and ULP boundaries matched Python.`

The journal also records:
- `ParamHashParity` loaded successfully and was subsequently removed.
- `GoldScalper` loaded successfully.
- `GoldScalper B0 initialized` with `param_hash=0f89c29664b88d84bae0c0e7334e4a5bbaf9dc9028e38ed684de9ddaf00b32f7`.

## 3. Audit disposition

This evidence verifies that, in the owner's supplied MT5 environment:
1. `GoldScalper.mq5` compiled with zero errors and zero warnings.
2. `ParamHashParity.mq5` compiled with zero errors and zero warnings.
3. The five V2 SHA-256 runtime vectors matched the expected hashes.
4. The parity script's ULP boundary checks passed against the Python contract.
5. The B0 EA loaded and initialized, reporting the vector-2 default parameter hash.

## 4. Provenance limitations

The supplied log does **not** state:
- the exact Git commit/source checkout SHA compiled;
- SHA-256 hashes of the two compiled source files;
- MetaEditor version/build;
- MT5 terminal version/build;
- OS/build environment.

Therefore, the compile and runtime result is accepted as owner-supplied MT5 evidence, but it is not independently bound by the log itself to audited source HEAD `925f910f09dc2ee178418d7e03ffd75cca1adcca044f52fb58c4e63ea4b85348`. The evidence closes the missing-result gap; recording source/build provenance remains a traceability follow-up.

This evidence does not prove the strategy modules are implemented, nor does it constitute a Strategy Tester backtest, forward test, broker execution test, or live-trading approval.
