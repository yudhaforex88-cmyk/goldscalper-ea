# Changelog

Format mengikuti Keep a Changelog; versi mengikuti Semantic Versioning.

## [Unreleased]
### Added
- Kerangka repositori, dokumen desain, dan stub modul.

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
- Refreshed the five legacy MQL5/Python parameter-hash golden vectors for EA version 1.1.0. This does not implement the deferred G-22 hash migration.
