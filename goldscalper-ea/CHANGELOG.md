# Changelog

Format mengikuti Keep a Changelog; versi mengikuti Semantic Versioning.

## [Unreleased]

### Added
- Document-control policy with a source-of-truth matrix, explicit role ownership, same-PR synchronization rules, and append-only audit/evidence controls.
- Documentation CI checks for local Markdown links, duplicate numbered sections, and protected historical audit records.
- Parameter inventory status addendum clarifying that the locked baseline predates the approved G-22/A07 numeric scale decision.

### Changed

- GS-PARAM-HASH-V2 migration for the 11 optimized parameter identity fields.
- `param_hash_version` telemetry column in config snapshot and run manifest (G0 schema 1.1).
- Strict ASCII numeric token validation and MQL5 signed-int32 compatibility in Python tooling.
- Regression tests for int32 bounds, numeric token rejection, signed-64 canonical overflow, and provenance invariance.

### Changed
- Extended the Python .set reader to support UTF-8 with/without BOM and UTF-16 LE with BOM; unsupported or invalid encodings now raise explicit errors.
- Implemented Owner-approved DEC-05 parsing: duplicate occurrences of any recognized optimized parameter are rejected, including repeated identical keys and alias/canonical collisions.
- Implemented Owner-approved DEC-06 parsing: accept only the 11 optimized parameters and two recognized provenance inputs (`InpHistorySource`, `InpTesterModel`); reject every other assignment key. Provenance inputs remain excluded from the optimized parameter vector.
- Recorded Owner-approved DEC-04: enforce step alignment only for optimizer-grid generation/validation; general `.set` parsing preserves off-grid values without rounding. Added a regression test for `InpMinSwingM5Atr=0.25`.
- README now identifies V2 as active and V1 as historical.
- `OnDeinit` skips manifest emission unless `OnInit` completed initialization.
- No strategy defaults, optimizer ranges/steps, or trading decisions are changed by this remediation.
