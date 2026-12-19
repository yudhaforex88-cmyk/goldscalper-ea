# ADR-CODING-B0 — Foundation implementation contract

**Status:** Proposed coding specification; subordinate to ADR-002.  
**Scope:** D-01 through D-09. This is a coding contract, not proof that B0 gates pass.

## 1. Scope and non-goals

B0 establishes deterministic shared contracts, configuration provenance, passive G0 logging, source lint and CI. It must not implement or alter trading strategy decisions, signal rules, risk policy, order execution, or parameter values. Strategy flow remains Market -> Signal -> Risk -> Trade. Logging remains passive.

## 2. Hash and provenance contract

### 2.1 Separate identities

- `param_hash`: optimized input values only, serialized in a canonical order and canonical numeric representation. It must not include software version fields.
- `constants_hash`: hash of the complete, explicitly enumerated strategy constants set that affects behavior. Telemetry-only values such as log_floor must not be included unless their inclusion is justified as a dataset compatibility field rather than behavior identity.
- `logic_hash`: identity of the normative logic contract/build inputs.
- `run_fingerprint`: composite identity including param_hash, constants_hash, logic_hash, ea_version, fractal_version, schema versions and relevant runtime provenance.
- `request_hash`: separate request-integrity fingerprint; its fields and canonicalization remain G-07 OPEN.

Do not silently preserve the current `param_hash` semantics if ADR-002 §8.4 still includes constants and versions; reconcile ADR-002 and implementation together before changing production hashes.

### 2.2 Numeric precision policy

The current Python parser rounds selected decimals to two places. This is not injective for inputs whose valid precision exceeds two decimal places. Before production parity is accepted, approve one policy:
1. serialize exact user-entered decimal text after strict normalization; or
2. define a per-parameter precision and reject inputs with excess precision rather than silently rounding.

The same policy must be implemented in MQL5 and Python. Locale commas, exponent notation, NaN/Infinity and overflow must be explicitly rejected or normalized by contract. Hash test vectors must include near-colliding values.

### 2.3 Constants extraction and golden vectors

Parse the authoritative canonical constants manifest from `Constants.mqh` (or generate both language artifacts from one source). Do not maintain an independent manually copied constant string in Python. Include every behavior-affecting constant and exclude telemetry-only configuration from behavior identity unless approved. Test five actual `.set` fixtures plus constants changes, missing fields, precision boundaries and invalid numeric inputs. Golden expected hashes must be reviewed against independently computed payloads.

## 3. CSV writer contract

- One writer/serialization owner per output file; concurrency behavior must be explicit for tester agents and live instances.
- Sanitize tokens and reject embedded delimiters/newlines/control characters in fields that are not quoted/escaped by the serializer.
- Use named/typed record construction or one canonical argument order; prevent reversed string argument mistakes.
- Distinguish normal deinitialization from INIT_FAILED and other initialization failure paths; write a manifest only when valid and record the failure path.
- Generate collision-resistant run IDs and detect collisions before file creation.
- Treat FolderCreate/open/write/flush/close failures as telemetry errors; do not halt or alter trading decisions.
- Validate header/row field counts and schema version. No row may be silently shifted.

## 4. Include dependency lint

- Source roots must include Experts, Include, Indicators and Scripts.
- Resolve project-relative includes and distinguish MQL5 standard-library includes from project includes.
- Compare actual include dependencies with ADR-002 §3.1; verify each module declares its own required includes.
- Scan all source files recursively; fail on unresolved project includes and missing required dependency declarations.
- Tests must include nested includes, angle-bracket standard includes, duplicate includes, missing includes and script roots.
- A comment claiming a dependency is not a substitute for an actual include.

## 5. .set encoding

Support UTF-8 with/without BOM and UTF-16 LE with BOM. Reject unsupported encodings with a clear error rather than lossy decoding. Fixtures must include actual MT5-style UTF-16 LE content, Unicode comments, optimizer metadata after `||`, CRLF/LF and malformed input.

## 6. Versioning and repository hygiene

Maintain one authoritative EA version source and derive or validate all mirrored values (MQL5 constants, Python defaults, README/release metadata). Add a B0 changelog entry and eliminate literal escaped newline artifacts in documentation. Inspect ZIP archives and duplicate nested directories before proposing deletion; preserve originals until contents and replacement are verified. Record cleanup decisions and hashes.

## 7. CI and local MT5 boundary

CI must check out the exact commit/ref reliably under the repository's object format, install pinned/controlled test tooling, run Python syntax checks, include lint and pytest. Validate the checkout approach against current GitHub Actions behavior and actual workflow logs. CI green does not prove MetaEditor compilation. MetaEditor compilation and MQL5/Python runtime parity require evidence from the user's Windows MT5 environment.

## 8. B0 exit gates

| Gate | Required evidence | Status in this document |
|---|---|---|
| MetaEditor compile | build log from target MT5/MetaEditor, zero errors; warnings disclosed | NOT VERIFIED |
| Include lint | successful run against full source roots and CI | NOT VERIFIED |
| Production hash parity | five real .set golden cases, MQL5 output equals Python output | NOT VERIFIED |
| CI | green run on current PR head | NOT VERIFIED |
| Repository hygiene | inspected archive/duplicate tree, documented disposition | NOT VERIFIED |

No gate is considered passed by specification alone. Do not merge PR #3 or declare B0 complete until each gate has independent evidence.

## 9. D-series disposition

D-01 constants extraction and production parity; D-02 precision/injectivity; D-03 constants coverage; D-04 separation of param_hash/run_fingerprint; D-05 CSV writer reliability; D-06 dependency lint; D-07 UTF-16 LE parsing; D-08 version/docs/fixture/CI hygiene; D-09 symbol-specific point/tick formatting. Each must be implemented and tested in a separately reviewable coding task. D-09 must use symbol properties (digits, point, tick size) rather than chart-wide assumptions.
