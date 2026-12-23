# Changelog

Format mengikuti Keep a Changelog; versi mengikuti Semantic Versioning.

## [Unreleased]
### Added
- Document-control policy with one canonical source-of-truth map and a single RACI matrix, module mapping, explicit role ownership, and same-PR synchronization rules.
- Append-only audit/evidence controls using trusted-base SHA-256 pins, full `docs/audit/**` protection, documentation change-impact checks, and CODEOWNERS review declarations.
- Kerangka repositori, dokumen desain, dan stub modul.
- GS-PARAM-HASH-V2 migration for the 11 optimized parameter identity fields; six optimized double inputs and five integer inputs.
- param_hash_version as the final column in both G0 CSV outputs, retaining schema 1.1.
- Schema-versioned G0 filenames and strict header/row validation in the Python CSV validator.
- Source-to-header mapping, precision, CSV escaping, header lifecycle, and negative regression tests.

### Changed
- Extended the Python .set reader to support UTF-8 with/without BOM and UTF-16 LE with BOM; unsupported or invalid encodings now raise explicit errors.
- Implemented Owner-approved DEC-05 parsing: duplicate occurrences of any recognized optimized parameter are rejected, including repeated identical keys and alias/canonical collisions.
- Implemented Owner-approved DEC-06 parsing: accept only the 11 optimized parameters and two recognized provenance inputs (`InpHistorySource`, `InpTesterModel`); reject every other assignment key. Provenance inputs remain excluded from the optimized parameter vector.
- Recorded Owner-approved DEC-04: enforce step alignment only for optimizer-grid generation/validation; general `.set` parsing preserves off-grid values without rounding. Added a regression test for `InpMinSwingM5Atr=0.25`.
- Documented independent audit remediation proposals A01-A06, expanded G-01..G-30 decision register, CSV anti-overfitting controls and B0 coding evidence requirements. No MQL5 strategy behavior or code was changed in this documentation update.
- Updated CI checkout to a SHA-256-compatible pinned actions/checkout release.
- Expanded MQL5 include lint to cover all source files under src/MQL5, including Scripts, while excluding external standard-library includes from project-path resolution.
- Explicitly allowed official parameter-hash .set fixtures while keeping other .set files ignored.
- Added an executable version consistency contract for VERSION, GS_EA_VERSION, Python defaults and the MQL5 property version mapping.
- Set the canonical project and EA version to 1.1.0; mapped it to MQL5 Market metadata version 1.100.
- Refreshed the five legacy MQL5/Python parameter-hash golden vectors for EA version 1.1.0 before G-22 completion; that earlier snapshot is superseded by the migration recorded below.

### Fixed
- Restored the baseline README, CHANGELOG history, ADR-002, A07, and historical audit/MT5 evidence snapshots rather than replacing those records in place.
- Preserved original README architecture, module responsibilities, development workflow, and governance references while updating G-22 status.
- Corrected README to identify GS-PARAM-HASH-V2 as active and V1 as legacy.
- Prevented G0 schema 1.1 output from being appended to legacy schema 1.0 files through versioned filenames and exact header checking.
- Escaped CSV string fields containing semicolons, quotes, carriage returns, or line feeds.
