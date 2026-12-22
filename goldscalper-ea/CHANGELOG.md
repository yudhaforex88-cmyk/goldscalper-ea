# Changelog

Format mengikuti Keep a Changelog; versi mengikuti Semantic Versioning.

## [Unreleased]

### Added
- Document-control policy with a source-of-truth matrix, explicit role ownership, same-PR synchronization rules, and append-only audit/evidence controls.
- Documentation CI checks for local Markdown links, duplicate numbered sections, and protected historical audit records.
- Parameter inventory status addendum clarifying that the locked baseline predates the approved G-22/A07 numeric scale decision.

### Added
- GS-PARAM-HASH-V2 migration for the 11 optimized parameter identity fields.
- `param_hash_version` telemetry column in config snapshot and run manifest (G0 schema 1.1).
- Strict ASCII numeric token validation and MQL5 signed-int32 compatibility in Python tooling.
- Regression tests for int32 bounds, numeric token rejection, signed-64 canonical overflow, and provenance invariance.

### Changed
- README now identifies V2 as active and V1 as historical.
- `OnDeinit` skips manifest emission unless `OnInit` completed initialization.
- No strategy defaults, optimizer ranges/steps, or trading decisions are changed by this remediation.
