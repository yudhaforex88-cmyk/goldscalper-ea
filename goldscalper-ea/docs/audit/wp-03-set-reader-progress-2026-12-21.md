# WP-03 .set Reader Progress — 2026-12-21

**Branch:** build/b0-foundation  
**Latest parser implementation:** `64d6a1bfbdff3845dd1d2ca88042cb8a0d301084668597e8608f47dbc1ad55af`  
**Status:** PARTIAL — encoding, DEC-05 duplicate rejection, and DEC-06 unknown-key allow-list implemented; DEC-04 and genuine MT5 fixtures remain open.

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

### Owner-approved duplicate detection implementation and CI evidence

Implementation commit:
- `7cb40708c54c1cca8f3c840ba28690f0c6a47388caac4b9f64a1e42b38a857e5`

Successful CI runs on that exact implementation commit:
- [Push #50726335413](https://github.com/yudhaforex88-cmyk/goldscalper-ea/actions/runs/50726335413) — success.
- [PR #50726342661](https://github.com/yudhaforex88-cmyk/goldscalper-ea/actions/runs/50726342661) — success.

Both job logs confirm:
- Include lint passed; 27 MQL5 source files scanned.
- Pytest: 26 passed (26 passed in 0.12s on push; 26 passed in 0.09s on pull request).

These runs verify the DEC-05 parser change and test suite on the exact implementation commit. They do not constitute MetaEditor/MT5 compile or runtime validation.

## 3. Owner decisions still required

### DEC-04 — Parameter step validation

The locked inventory records InpMinSwingM5Atr range 0.2–0.5 and step 0.1. Fixture case_05.set supplies 0.25, which is within the stated range but not on the 0.1 optimizer grid.

The Owner must decide whether step constraints apply only to optimizer-grid generation/validation or are mandatory for every .set input. The implementation must not round 0.25 to another value.

### DEC-05 — Duplicate keys and alias collisions

**Owner decision: APPROVED 2026-12-21.**

The reader rejects a file with a parse error when any of the 11 recognized optimized parameters occurs more than once after alias-to-canonical resolution. It rejects both repeated identical source keys and alias/canonical collisions. The diagnostic includes the filename, canonical optimized parameter, both source names and both line numbers. No first-write-wins or last-write-wins behavior is permitted.

Implementation:
- `tools/param_hash.py` records the first source key and line for each recognized canonical parameter.
- A second occurrence raises `ValueError` before returning a parameter dictionary.
- Two test cases cover repeated identical keys and alias/canonical collisions, including diagnostic line information.

This policy does not cover duplicate occurrences of the two known non-optimized provenance inputs. Handling of unknown assignment keys is governed separately by DEC-06.

### DEC-06 — Unknown keys

**Owner decision: APPROVED 2026-12-21.**

The parser accepts the 11 optimized parameters (their aliases or canonical names) and these two known non-optimized provenance inputs:
- `InpHistorySource`
- `InpTesterModel`

The two provenance inputs are recognized but are not returned in the optimized parameter dictionary and are not members of `param_hash`. Any other `key=value` assignment is rejected with a hard parse error containing filename, line number, and unknown key.

Implementation:
- `tools/param_hash.py` defines the two known provenance input names in an explicit allow-list.
- Unknown assignment keys raise `ValueError`; no warning-only or silent-ignore path remains.
- Tests cover rejection of unknown assignment keys and acceptance/exclusion of both known provenance inputs.

**Boundary:** blank lines, comments, and non-assignment lines retain their existing skip behavior. Duplicate handling for the two provenance inputs is not decided here. DEC-04 step validation remains OPEN.

### DEC-06 implementation and CI evidence

Implementation commit:
- `64d6a1bfbdff3845dd1d2ca88042cb8a0d301084668597e8608f47dbc1ad55af`

Successful CI runs on that exact commit:
- [Push #50727284899](https://github.com/yudhaforex88-cmyk/goldscalper-ea/actions/runs/50727284899) — success.
- [PR #50727290011](https://github.com/yudhaforex88-cmyk/goldscalper-ea/actions/runs/50727290011) — success.

Both job logs confirm:
- Include lint passed; 27 MQL5 source files scanned.
- Pytest: 29 passed (0.15s on push; 0.22s on pull request).

These runs verify the DEC-06 implementation and tests on the exact implementation commit. They do not constitute MetaEditor/MT5 compile or runtime validation.

## 4. Genuine MT5 .set exports required

WP-03 requires five actual .set exports from MT5/MetaEditor. The existing five repository fixtures are not yet proven to be native MT5 exports and cannot satisfy that requirement by assumption.

The eventual fixture set should preserve source provenance and original bytes so encoding, BOM, newline style, Unicode comments and MT5 optimizer metadata can be assessed from actual files. Do not rewrite these original exports as part of ingestion.

## 5. Scope boundary

The implementation covers encoding detection/decoding, DEC-05 duplicate optimized-key rejection, and DEC-06 unknown assignment-key rejection. It does not:
- Decide DEC-04 step validation.
- Add range/step validation.
- Change the 11-parameter ordering or legacy hash payload.
- Change MQL5 source, strategy logic, trading rules or input defaults.
- Claim G-22 hash migration or G3 acceptance.

**WP-03 remains PARTIAL.** DEC-04 step semantics and acceptance of five genuine MT5 exports remain open.
