# ADR-CODING-B0 — Foundation implementation contract

**Status:** Proposed coding specification; subordinate to ADR-002 and proposed A06. A05's G-22 identity decision is approved and incorporated into ADR-002 §8.4.  
**Scope:** D-01 through D-09 and audit findings BC-01 through BC-09.  
**No code changes authorized:** This document is a coding contract, not proof that B0 gates pass.

## 1. Scope and non-goals

B0 establishes shared contracts, configuration provenance, passive G0 logging, source lint and CI. It must not implement or alter strategy decisions, signal rules, risk policy, order execution or parameter values. Strategy flow remains Market → Signal → Risk → Trade. Logging remains passive.

No code change based on A01–A06 is allowed until the relevant amendment and owner decisions are approved and incorporated into ADR-002.

## 2. Hash and provenance contract — D-01..D-04 / BC-01..BC-04

### 2.1 Identity hierarchy

The current B0 MQL5/Python implementation still includes constants_hash, ea_version and fractal_version in param_hash. This is a legacy implementation that conflicts with the approved ADR-002 §8.4 contract. Do not silently change it; a separate approved coding plan must migrate it to the new identity hierarchy and a new hash format version.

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

[APPROVED PRINCIPLE] Use fixed per-parameter scaled-integer canonicalization; reject excess precision and do not silently round. Numeric scales and comparison tolerance remain OPEN pending review/approval of docs/parameter-inventory.md. Hash parity cannot be declared until the approved scale table is implemented identically in MQL5 and Python.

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

run_fingerprint must list exact ordered fields and serialization. It must not be an undefined phrase such as “relevant runtime provenance”. ADR-002 §8.4 defines the approved hierarchy; the precise machine-readable manifest and canonical serializer are engineering deliverables. Numeric parameter scales/tolerance remain OPEN.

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

CI must check out the exact PR commit/ref and use a checkout strategy verified against this repository's SHA-256 Git object format. The previous CI run #15 failed during checkout according to the earlier audit; the current HEAD CI result must be checked independently.

CI must run Python syntax checks, include lint and pytest. CI green does not prove MetaEditor compilation or MQL5/Python runtime parity.

MetaEditor compilation and MT5 parity require evidence from the user's Windows MT5 environment. Do not claim these checks passed without their actual logs/output.

## 8. Evidence package — BC-09

Store evidence under docs/audit/evidence/ with:
- MetaEditor build log including terminal/editor build version, EA source commit, errors and warnings;
- five pairs of Python/MQL5 parity outputs, input fixture hashes and output hashes;
- CI run URL and exact head SHA;
- lint and pytest logs;
- repository hygiene inventory and hashes;
- evidence manifest with SHA-256 for each artifact and date/environment.

Evidence files are not fabricated by this specification. B0 stays NOT VERIFIED until genuine evidence is attached and reviewed.

## 9. B0 exit gates

| Gate | Required evidence | Current status |
|---|---|---|
| MetaEditor compile | build log from target MT5/MetaEditor, zero errors; warnings disclosed | NOT VERIFIED |
| Include lint | successful full-root lint locally and in CI | NOT VERIFIED on current HEAD |
| Production hash parity | five genuine MT5 .set cases read by both MQL5 and Python; matching outputs | NOT VERIFIED |
| CI | green run on exact current PR head | NOT VERIFIED |
| Repository hygiene | archive/duplicate inventory, unique-content disposition and hashes | NOT VERIFIED |

D-01 through D-09 remain implementation work packages. No gate is passed by a specification, Python-only test, lint on an earlier commit, or a document audit. PR #3 must not be merged and B0 must not be declared complete until every gate has independent evidence.
