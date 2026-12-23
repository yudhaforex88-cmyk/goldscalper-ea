# ADR-CODING-B0 — Foundation implementation contract

**Status:** Proposed coding specification; subordinate to ADR-002 and proposed A06. A05's G-22 identity decision is approved and incorporated into ADR-002 §8.4.  
**Scope:** D-01 through D-09 and audit findings BC-01 through BC-09.  
**No code changes authorized:** This document is a coding contract, not proof that B0 gates pass.

## 1. Scope and non-goals

B0 establishes shared contracts, configuration provenance, passive G0 logging, source lint and CI. It must not implement or alter strategy decisions, signal rules, risk policy, order execution or parameter values. Strategy flow remains Market → Signal → Risk → Trade. Logging remains passive.

No code change based on A01–A06 is allowed until the relevant amendment and owner decisions are approved and incorporated into ADR-002.

## 2. Hash and provenance contract — D-01..D-04 / BC-01..BC-04

### 2.1 Identity hierarchy

The former B0 MQL5/Python implementation included constants_hash, ea_version and fractal_version in param_hash. That GS-PARAM-HASH-V1 behavior is legacy only. The approved migration to GS-PARAM-HASH-V2 is specified by ADR-002-A07 and the implementation plan docs/superpowers/plans/2026-12-21-g22-scaled-param-hash-plan.md.

The approved ADR-002 §8.4 contract defines these distinct identities:
- param_hash: canonical optimized parameter vector;
- constants_hash: canonical behavior-affecting constants manifest;
- logic_hash: explicit versioned manifest of approved logic sources/contracts and build inputs;
- run_fingerprint: composite exact run/build/config identity;
- compatibility_key: approved dimensions for pooling comparisons;
- run_key: deterministic identity over full parameters, compatibility identity, exact interval and test mode.

The identity hierarchy and field purposes are approved under G-22. Exact machine-readable manifests, canonical serialization and implementation details remain engineering deliverables. Do not implement until a separate coding plan is approved.

### 2.2 Precision policy — BC-01

The option “serialize exactly the decimal text typed by the user” is not viable for MQL5 input double: the EA receives a binary double value, not the original UI text. Reformatting that value cannot recover whether the user typed 0.1 or 0.1000000000000000.

[APPROVED] Use the A07 per-parameter scale table and reject values more than 1 ULP from the scaled integer in IEEE-754 binary64. Python parses .set tokens as Decimal, converts to binary64, and applies the same scale multiplication and bit-distance rule. No fixed epsilon, decimal rounding, or silent rounding is permitted. The locked parameter inventory v0.1 remains unchanged; A07 is the separate scale decision.

### 2.3 Constants completeness and provisional status — BC-02

A complete constants_hash cannot be certified while behavior-affecting values remain OPEN (DD tiers, session times, spread/margin thresholds, score weights, zone geometry, TP/BE and related policy).

A provisional fingerprint may be emitted for provenance/debugging only if visibly marked PROVISIONAL. Data using it is not eligible for optimization selection, cross-run pooling or final candidate claims.

Required completeness check:
- enumerate every GS_* constant;
- classify it as behavior-affecting or telemetry/build-only;
- link each behavior-affecting value to an approved ADR decision;
- maintain an explicit allowlist for telemetry/build-only values;
- fail validation on an unclassified constant.

The B0 gate is “classification mechanism verified and provisional data barred from selection”; final complete constants_hash remains blocked until all strategy constants are approved. This proposed gate interpretation requires owner approval.

### 2.4 Logic and run fingerprint material — BC-03

The implementation must define a versioned machine-readable logic manifest listing exact relative file paths, SHA-256 content identities and relevant build/compiler inputs. CI must verify the calculated logic_hash against the manifest and fail when a logic-bearing file changes without an intentional manifest/version update.

run_fingerprint must list exact ordered fields and serialization. It must not be an undefined phrase such as “relevant runtime provenance”. ADR-002 §8.4 and A07 define the approved hierarchy, per-parameter scales, V2 payload, and one-ULP binary64 rule. The machine-readable manifest and cross-language parity harness remain engineering deliverables.

## 3. CSV writer contract — D-05 / BC-05

- One writer/serialization owner per output family. Choose and test either isolated per-run files or an explicit shared-file locking strategy; do not leave concurrency behavior unspecified.
- Sanitize tokens and reject embedded delimiters/newlines/control characters unless serializer escaping is formally defined.
- Use typed/named record construction or one canonical argument order; add tests for reversed string arguments and column shifts.
- Distinguish normal deinitialization from INIT_FAILED and other initialization failure paths.
- Specify where initialization failure is recorded if the normal run_manifest cannot be written.
- Handle REASON_CHARTCHANGE and REASON_PARAMETERS without accidental duplicate manifests for one logical run.
- Generate collision-resistant run IDs and deterministic run_key; detect collisions before output.
- Treat FolderCreate/open/write/flush/close failures as telemetry errors; they must not halt or alter trading decisions.
- Validate header/row field count and schema version.
- Rename history_from/history_to if they actually mean observed run start/end; schema version migration must follow ADR-002 §7.2.
- Required tests: two parallel instances, file-open/write failures, INIT_FAILED, chart/timeframe change, parameter change, token sanitization, row-width mismatch, duplicate run identity.

## 4. Include dependency lint — D-06 / BC-06

The dependency source must be machine-readable and single-source. Proposed file: docs/coding/dependency-manifest.json.

The manifest/lint contract must:
- include Experts, Include, Indicators and Scripts source roots;
- distinguish MQL5 standard-library includes from project includes;
- resolve project-relative paths and nested includes;
- compare actual dependencies with the approved architecture dependency table;
- check that each module declares its own dependencies;
- fail for unresolved project includes or missing required dependencies;
- test duplicate includes, angle-bracket standard includes, nested paths, missing includes and Script roots.

A01's proposed TradePlanner/TradeMath/SignalContext dependencies are not normative until approved. The lint must not implement a proposed dependency that is absent from the approved ADR/manifest.

## 5. MT5 .set encoding — D-07

Support UTF-8 with/without BOM and UTF-16 LE with BOM. Reject unsupported encodings with a clear error rather than lossy decoding.

Fixtures must include genuine MT5-exported .set files supplied from MetaEditor/MT5, UTF-16 LE BOM, Unicode comments, optimizer metadata after ||, CRLF/LF and malformed input. Do not label hand-written UTF-8 fixtures as genuine MT5 exports.

The same source fixture/vector must feed Python and MQL5 parity tests. The current MQL5 test's hard-coded values are not sufficient evidence.

## 6. Versioning, documentation and repository hygiene — D-08 / GV-05 / GV-07

Maintain one authoritative EA version source and derive or validate every mirror: VERSION, GS_EA_VERSION, property version, Python defaults and parity metadata. Add a consistency test that fails on drift. Add a B0 changelog entry.

Add a documentation lint that detects literal backslash-n sequences where actual newlines are expected, malformed Markdown code spans, and broken repo-relative references.

Repository paths must state their root. Files under .github are at repository root, not under goldscalper-ea/. Use repository-root-relative paths when linking those files.

Inspect ZIP archives and duplicate nested directories before proposing deletion. Preserve originals until unique content is inventoried, hashes are recorded and owner disposition is known. No destructive cleanup is included in this documentation phase.

## 7. CI and local MT5 boundary

CI must check out the exact PR commit/ref and use a checkout strategy verified against this repository's SHA-256 Git object format.

Historical context: the earlier audit's CI run #15 failed during checkout. That failure is superseded by the successful B0 remediation runs below; it is historical context, not the current CI status.

**Verified CI evidence as of 2026-12-21:**
- Push run [#143](https://github.com/yudhaforex88-cmyk/goldscalper-ea/actions/runs/50712263685) and PR run [#144](https://github.com/yudhaforex88-cmyk/goldscalper-ea/actions/runs/50712270624) completed successfully on source commit `4f8d719eecbdf1c1b4a8e34fed36a33bb5f498b646ee6142a8dc25df10845449`.
- Push run [#50724370575](https://github.com/yudhaforex88-cmyk/goldscalper-ea/actions/runs/50724370575) and PR run [#50724375205](https://github.com/yudhaforex88-cmyk/goldscalper-ea/actions/runs/50724375205) completed successfully on documentation/evidence HEAD `09d0203d4a2e7aa4bf8d117666df47cc9f88f632f398584caf323f42b75be808`.
- Latest push run [#50725202994](https://github.com/yudhaforex88-cmyk/goldscalper-ea/actions/runs/50725202994) and PR run [#50725207557](https://github.com/yudhaforex88-cmyk/goldscalper-ea/actions/runs/50725207557) completed successfully on WP-11 HEAD `6ea4312a7bbd8e25d7ffc16406aa7286c1c96363f3f2e314bc8eabd9c288fa07`.
- The #50725202994 job completed Python syntax, include lint, and pytest steps successfully. Its log reports `include lint passed: 27 MQL5 source files scanned` and `19 passed in 0.07s`.

The latest verified CI SHA for this snapshot is `6ea4312a...`; any later commit must have its own CI result before G4 is carried forward. CI green does not prove MetaEditor compilation or MQL5/Python runtime parity.

MetaEditor compilation and MT5 parity require evidence from the Owner's Windows MT5 environment. The Owner-supplied rerun at 2026-12-21 11:52 WITA is recorded in `docs/audit/evidence/WP-09-EVIDENCE-2026-12-21.md`: `GoldScalper.mq5` and `ParamHashParity.mq5` compiled with zero errors and zero warnings against source commit `4f8d719e...`. The MetaEditor and terminal build numbers were not included. The five runtime vectors passed under the legacy `CONST_V1` test contract; this is not full G-22 parity.

## 8. Evidence package — BC-09

Store evidence under docs/audit/evidence/ with:
- MetaEditor build log including terminal/editor build version, EA source commit, errors and warnings;
- five pairs of Python/MQL5 parity outputs, input fixture hashes and output hashes;
- CI run URL and exact head SHA;
- lint and pytest logs;
- repository hygiene inventory and hashes;
- evidence manifest with SHA-256 for each artifact and date/environment.

Evidence files are records of observed artifacts, not a substitute for testing. Current evidence and limitations are recorded in `docs/audit/evidence/WP-09-EVIDENCE-2026-12-21.md`; each gate below has its own status. B0 is not fully accepted while a required gate remains PARTIAL or NOT VERIFIED.

## 9. B0 exit gates

| Gate | Required evidence | Current status |
|---|---|---|
| MetaEditor compile | Owner-supplied MetaEditor compile logs, source bound to commit `4f8d719e...`; both files 0 errors / 0 warnings. MetaEditor/terminal build numbers absent. | PASS |
| Include lint | CI run #50725202994 on exact WP-11 HEAD `6ea4312a...`; 27 MQL5 source files scanned, lint passed. | PASS |
| Production hash parity | 5/5 legacy golden vectors passed in MQL5; harness still uses `CONST_V1`, values remain hard-coded in MQL5, and G-22 actual-constants/scaled-integer contract is not implemented. | PARTIAL |
| CI | Push #50725202994 and PR #50725207557 both green on exact WP-11 HEAD `6ea4312a...`. Later commits require fresh runs. | PASS on recorded HEAD |
| Repository hygiene | WP-09 archive inventory, ZIP SHA-256, contents/overlap/unique-path disposition, and Owner DEC-09 preservation approval recorded. ZIP retained unchanged. | PASS (WP-09) |

D-01 through D-09 remain implementation work packages. No gate is passed by a specification, Python-only test, lint on an earlier commit, or a document audit. PR #3 must not be merged and B0 must not be declared complete until every gate has independent evidence.
