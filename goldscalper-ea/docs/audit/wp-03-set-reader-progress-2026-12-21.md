# WP-03 .set Reader Progress — 2026-12-21

**Branch:** build/b0-foundation  
**Current branch HEAD at report preparation:** fbed6106414b0624b4b4bf145d329c0c92a727b5ffde7359ee590637110e6646  
**Status:** PARTIAL — encoding subtask implemented and CI-verified on code/test commit; Owner policy and genuine MT5 fixtures remain open.

## 1. Current parser behavior before WP-03

The Python reader in tools/param_hash.py:
- Read text using UTF-8 with optional UTF-8 BOM handling only.
- Recognized aliases and canonical keys for the 11 optimized parameters.
- Silently ignored keys not present in its 11-parameter alias map.
- Stored recognized values in a dictionary; repeated keys or alias/canonical collisions silently overwrote the prior value (last-write-wins).
- Did not enforce numeric range/step validation as part of read_set.

The five tracked fixtures under tests/fixtures/param_hash/ are plain-text fixtures containing the 11 optimized parameter lines. Their provenance as genuine MetaTrader 5 exports has not been demonstrated in the repository. They must not be described as genuine MT5 exports without Owner-supplied source evidence.

## 2. Implemented encoding subtask

### Code

File changed:
- tools/param_hash.py

The reader now:
- Supports UTF-8 without BOM.
- Supports UTF-8 with BOM.
- Supports UTF-16 LE with BOM.
- Rejects UTF-16 BE with an explicit unsupported-encoding error.
- Rejects UTF-16 without a BOM with an explicit unsupported-encoding error.
- Rejects invalid UTF-8 with an explicit error; no lossy replacement decoding is used.

### Tests

File changed:
- tests/python/test_param_hash.py

Five tests were added:
1. UTF-8 with BOM.
2. UTF-16 LE with BOM.
3. UTF-16 BE rejection.
4. UTF-16 without BOM rejection.
5. Invalid UTF-8 rejection.

### CI evidence

Code/test commit:
- f9d5a21d2deec9bb8729415ce4873c4fcc84ac4c31d02dc4d5b1f32eff92ce34

Successful CI runs on that exact commit:
- [Push #50725585058](https://github.com/yudhaforex88-cmyk/goldscalper-ea/actions/runs/50725585058) — success.
- [PR #50725590136](https://github.com/yudhaforex88-cmyk/goldscalper-ea/actions/runs/50725590136) — success.

Push job log:
- Include lint passed; 27 MQL5 source files scanned.
- Pytest: 24 passed in 0.11s.

Subsequent commits updated tools documentation and CHANGELOG only:
- 3af06ea2b72aaf01bac2009a864ad7b7e4983d0daa583481e99abfd4ce33a845
- fbed6106414b0624b4b4bf145d329c0c92a727b5ffde7359ee590637110e6646

The CI runs triggered by those documentation follow-ups are tracked separately; the branch HEAD must not be labelled CI-verified until those exact runs complete.

## 3. Owner decisions still required

### DEC-04 — Parameter step validation

The locked inventory records InpMinSwingM5Atr range 0.2–0.5 and step 0.1. Fixture case_05.set supplies 0.25, which is within the stated range but not on the 0.1 optimizer grid.

The Owner must decide whether step constraints apply only to optimizer-grid generation/validation or are mandatory for every .set input. The implementation must not round 0.25 to another value.

### DEC-05 — Duplicate keys and alias collisions

The reader must detect duplicate occurrences, including:
- The same recognized key repeated.
- An alias and its canonical key both mapping to the same optimized parameter.

No silent last-write-wins behavior is acceptable under WP-03. The exact Owner-approved reject/report policy is still pending. Current implementation has not yet changed this behavior.

### DEC-06 — Unknown keys

Current read_set ignores keys outside the 11 optimized aliases. Inputs.mqh also declares two non-optimized provenance inputs:
- InpHistorySource
- InpTesterModel

These are known EA inputs but are not members of the optimized parameter vector. The parser's inventory should distinguish known non-optimized inputs from genuinely unknown keys. Owner policy for truly unknown keys (reject or warning/report) remains pending.

## 4. Genuine MT5 .set exports required

WP-03 requires five actual .set exports from MT5/MetaEditor. The existing five repository fixtures are not yet proven to be native MT5 exports and cannot satisfy that requirement by assumption.

The eventual fixture set should preserve source provenance and original bytes so encoding, BOM, newline style, Unicode comments and MT5 optimizer metadata can be assessed from actual files. Do not rewrite these original exports as part of ingestion.

## 5. Scope boundary

The completed change covers encoding detection/decoding only. It does not:
- Choose DEC-04, DEC-05 or DEC-06.
- Add range/step validation.
- Change the 11-parameter ordering or legacy hash payload.
- Change MQL5 source, strategy logic, trading rules or input defaults.
- Claim G-22 hash migration or G3 acceptance.

**WP-03 remains PARTIAL.** Proceed to duplicate/unknown-key behavior only after the corresponding Owner decisions are recorded; complete fixture acceptance only after five genuine MT5 exports are supplied.
