# PR #6 — G-22 Remediation Disposition

Repository: yudhaforex88-cmyk/goldscalper-ea
PR: #6 — fix/g22-independent-review-remediation
Audit basis: independent audit by Claude dated 2026-12-23
Audited HEAD: 1e3478bc0a297531ecc5d7f785ec924998fb31e8443721c13329309652baabbf
Owner decision: 2026-12-23 — keep G0 schema 1.1 and append param_hash_version as the final field in both files.

## Historical record preservation

The original historical files were restored from their exact PR #6 base blobs:
- docs/audit/independent-audit-report-2026-12-22-g22.md
- docs/audit/evidence/MT5-G22-COMPILE-PARITY-2026-12-22.md
- docs/amendments/ADR-002-A07-parameter-scale-and-ULP.md

README and CHANGELOG use the full baseline versions with additive G-22 updates. ADR-002 is restored from baseline before recording the Owner-approved schema decision. This is a separate addendum; historical audit and MT5 evidence were not rewritten.

## Finding dispositions

| Finding | Remediation | Verification boundary |
|---|---|---|
| F-01 High | Restored historical audit, owner MT5 evidence and A07 baseline blobs. | Verify blob SHAs equal base. |
| F-02 High | param_hash_version is the final field in both headers and rows; schema stays 1.1. | Source, docs, validator and tests must agree. |
| F-03 High | Versioned filenames _v1_1; exact header check before append. | Static check only until MT5 runtime test. |
| F-04 Medium | Added row field mapping, six double precision assertions, delimiter/header/lifecycle guards and validator negative tests. | CI/Python test required; not an MT5 runtime substitute. |
| F-05 Medium | README identifies V2 as active and V1 as legacy. | Documentation updated. |
| F-06 Medium | Six optimized double inputs are identified by name. | Source-to-row assertions enumerate all six. |
| F-07 Medium | Full README and CHANGELOG baseline restored with additive G-22 updates. | Review diff against base. |
| F-08 Low | ADR-002 restored from base; duplicate trailing §8.4 removed; schema decision recorded under §7.2 and §12. | Verify single §8.4. |

## Owner-approved G0 contract

- Schema version remains 1.1.
- param_hash_version is last in config_snapshot (32 fields) and run_manifest (17 fields).
- Output files are config_snapshot_v1_1.csv and run_manifest_v1_1.csv.
- Existing versioned files are checked against the exact expected header before append.
- Legacy 1.0 files are not reused by the 1.1 writer.
- Dynamic string fields use CSV escaping for delimiters, quotes, CR and LF.

## Scope and outstanding Owner validation

No strategy rules, trading decisions, parameter defaults, optimizer ranges or optimizer steps are changed.

The independent audit did not test MetaEditor compilation or MT5 runtime behavior. Owner-side validation is still required:

1. Compile the exact remediation source in MetaEditor and record build, result and source SHA-256.
2. Test with a pre-existing schema 1.0 file in FILE_COMMON; verify it remains unchanged and a separate 1.1 file is created.
3. Verify config snapshot and manifest header/row widths (32 and 17).
4. Verify field escaping and failed-init behavior in MT5.
5. Re-run parameter-hash parity against this exact source and record MQL5 file hashes.

Non-blocking notes including action pinning, concurrent optimizer file sharing and EA patch-version policy remain separate. No claim of MT5 compilation, runtime parity, Strategy Tester validity, or trading readiness is made.
