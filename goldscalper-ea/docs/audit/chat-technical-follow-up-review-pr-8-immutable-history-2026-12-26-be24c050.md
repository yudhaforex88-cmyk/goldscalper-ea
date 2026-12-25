# Formal Exact-SHA Follow-up Audit — PR #8 Immutable-History Remediation

**Repository:** yudhaforex88-cmyk/goldscalper-ea  
**Pull Request:** #8  
**Audit date:** 2026-12-26  
**Scope:** Follow-up review of AUD-PR8-IH-01, AUD-PR8-IH-02, and AUD-PR8-IH-03 only. Not a B1 Account & Clock implementation audit.

## 1. Exact review target

The requested refs were read independently before inspection and rechecked immediately before report publication:

- Base branch docs/g22-document-control: ae207978704e97fb2fa92b0cd28292a794ecfc713a83731e37cf81c5a3cdb14b.
- Head branch docs/b1-account-clock-design: be24c0502a53586c1e01494bf9d34c64bda430ca231eaa7a8fc8dd5d6878d279.
- PR #8 event metadata Base SHA / merge-base: 3d7bf1c193992c21afb48b4eb1d128478646c29a2dfaacd7894ce3d0964f90ac.

Both live branch refs matched the exact requested pair. The PR metadata SHA is a distinct merge-base reference and was not substituted for the live Base HEAD. PR #8 is Open and not merged. At the time of review GitHub reported mergeable=false, mergeable_state=dirty; the PR API's stored Base SHA remained the older merge-base metadata.

## 2. Methodology and diff scope

- Inspected PR metadata, live branch refs, exact Base and Head file contents, GitHub compare results, commit history, Actions run metadata, check-runs, and workflow job logs.
- Compared the incremental remediation range 2c783b591e1753eab680bf550ddd2386d17f5e8933edd490d548d5b0524fd807..be24c0502a53586c1e01494bf9d34c64bda430ca231eaa7a8fc8dd5d6878d279.
- The incremental diff contains exactly three files:
  1. goldscalper-ea/docs/governance/PROJECT-CONTINUITY-CHECKPOINT.md — +63 / -0.
  2. goldscalper-ea/scripts/lint_docs.py — +49 / -6.
  3. goldscalper-ea/tests/python/test_lint_docs.py — +138 / -0.
- No fourth file was changed in this incremental range. The broader Base-to-Head comparison includes earlier PR #8 documentation work and is not the incremental remediation scope.

## 3. Parser security and fail-closed assessment

The exact Head implementation of parse_legacy_history_exceptions() was inspected.

Verified implementation behavior:

- Rejects a top-level value that is not a Python dict/object.
- Requires version to be an integer exactly equal to 1; explicitly rejects booleans before integer comparison.
- Requires the top-level exceptions field and requires it to be a list.
- Requires each entry to be a dict/object.
- Requires all four fields: path, initial_addition_commit, permitted_modification_commits, and final_content_sha256.
- Checks field types explicitly before path normalization or regex validation; it does not coerce untrusted field values through str().
- Calls normalize_repo_path() only after verifying that path is a string.
- Retains lowercase 64-character hexadecimal validation for commit IDs and final content SHA-256.
- Retains protected-audit-path validation, duplicate normalized-path rejection, duplicate permitted commit rejection, and rejection where the initial-addition commit conflicts with a permitted modification commit.
- Raises ValueError for invalid schema values. The repository lint flow catches this and reports a history/change-impact check failure, failing closed rather than silently ignoring the invalid trusted manifest.

The trusted Base manifest is valid JSON and contains exactly one exception entry for the expected historical report, the expected initial addition, the two expected permitted edits, and the expected final digest.

## 4. Regression-test assessment

### AUD-PR8-IH-01 — manifest deletion

**VERIFIED.** A dedicated test calls check_protected_history_changes([("D", path)], {}, {}) for the exact manifest path and asserts one append-only error. The older test for modification remains separate and tests status M.

### AUD-PR8-IH-02 — parser and exception-isolation tests

**PARTIALLY VERIFIED.** Substantive tests and assertions were inspected:

- missing top-level exceptions: expects a ValueError with the required-field diagnostic;
- invalid versions: parameterized over None, dict, string, integer 2, True, and False, expecting the unsupported-version diagnostic;
- non-array exceptions: parameterized over null, dict, string, and integer, expecting the array diagnostic;
- non-object entry: expects the entry-object diagnostic;
- missing required entry field: deletes final_content_sha256 and asserts that field is named in the error;
- malformed field types: exercises all four fields with incompatible values;
- duplicate exception paths: duplicates an entry and asserts duplicate-path rejection;
- duplicate permitted commit IDs: duplicates a commit and asserts duplicate/conflicting-commit rejection;
- unsupported version: separately tests version 2;
- report A / report B isolation: creates and modifies report B, supplies an exception map only for report A, and asserts report B still produces the changed-again error;
- manifest deletion: dedicated negative test as above.

Remaining test gaps:

1. There is no direct regression test passing a non-object top-level payload (for example list, string, or null) to parse_legacy_history_exceptions(). The implementation rejects it, but this branch is not pinned by a test.
2. The malformed-field test uses pytest.raises((TypeError, ValueError)) without matching the specific field-type diagnostic. It would also pass if a future regression accidentally raised a raw TypeError downstream. The implementation currently has explicit type guards, but the assertion could be stronger.
3. The report A/report B test exercises check_new_audit_file_history() using a supplied exception dictionary; it does not run the entire trusted-manifest loading path in that scenario. Existing separate tests cover trusted Base precedence and candidate self-authorization.

Thus the core requested negative cases are present, but the parser's top-level non-object guard and exact field-type diagnostics do not yet have strong direct regression assertions.

### AUD-PR8-IH-03 — checkpoint freshness

**PARTIALLY VERIFIED.** The checkpoint now records:
- previous Audit Chat disposition and report publication;
- the limited Owner authorization for parser hardening;
- parser validation rules;
- regression-test scope;
- implementation/test commits;
- Push CI #454 and #455 evidence, including 119 tests.

However, the checkpoint still ends with the earlier note that PR CI had not yet been observed for the prior candidates. It does not record the exact candidate Head be24c050..., Push CI #456, its 119-test result, or the current absence of PR CI for this exact Head. It therefore does not yet provide a fresh final validation record for this audit target.

## 5. Trusted Base manifest and immutable-history integrity

### Trusted Base source

The manifest was fetched from the exact trusted Base SHA, not from the candidate branch:

- Path: goldscalper-ea/docs/audit/legacy-history-exceptions-2026-12-25.json.
- Trusted Base Git blob: ff7c7b1c7f9d870c141e7d16b3901f594e21427764b46dca14efbef08ede950d — matches the expected blob.
- The manifest path is absent from the candidate tree because it is a Base-side trusted policy file; the candidate does not supply its own policy copy.
- The linter loads it with git show <base-ref>:<path> after checking the path in the trusted Base ref. Missing manifest returns no legacy exceptions.

The manifest authorizes only:
- exact path docs/audit/chat-technical-review-pr-8-f01-f02-a12-2026-12-25-4a785b8a07a4.md;
- initial addition 7e85161b90282d7ab2a1b2d4c66b27983e054b0a9c78f30c2af276a786017725;
- permitted modification commits c95dfb5c594433c227119670d5b37a95bc4cfe1ba293e0c53c43210276e0051b and 6eafe39500dc2527d22023c7f6f6534f6e2343a57ddc34df332117bccb0cc7e8;
- final raw-content SHA-256 b41ec3c429f9eb596c57faee4d7f3b2f27705d07bf697993a0bc8793c1b4c38d.

No global allowlist expansion or second legacy report exception was found in the manifest.

### Protected content

At exact candidate Head:

- Historical report Git blob: 6ddd478a5229e961d291a01a2b1cabed70caf674e508987125b80b53b0cac492 — expected blob matches.
- Historical report raw-content SHA-256 independently recomputed from fetched content: b41ec3c429f9eb596c57faee4d7f3b2f27705d07bf697993a0bc8793c1b4c38d — expected digest matches.
- A11 blob: c50525cd94cc9ce315148fece8c99fff5dcad1539813aa6c3d86f76aa773973d — expected matches.
- A12 blob: 235633255df3e5b2560d5cfceddcc21c41f2c3dbc09df2ef7465a1a36bbba27c — expected matches.

The incremental diff contains no historical report, A11, A12, or manifest change.

## 6. CI evidence

### Push CI #456

- Run ID: 51808447555.
- Event: push.
- Exact Head SHA: be24c0502a53586c1e01494bf9d34c64bda430ca231eaa7a8fc8dd5d6878d279.
- Status: SUCCESS.
- Job: python-and-source-lint — SUCCESS.
- Python syntax: PASS.
- MQL5 include dependency lint: PASS; 28 source files scanned.
- Documentation / immutable-history / change-impact lint: PASS.
- Pytest: 119 passed in 1.59s.

The run metadata and check-run both identify the exact audited Head SHA.

### PR CI for exact Head

No PR-event workflow run was returned for exact SHA be24c050.... The commit's check-runs endpoint shows only python-and-source-lint from Push CI #456. No PR CI result on the exact target was found.

PR CI #450 belongs to the previous SHA 2c783b591e... and is not valid evidence for this candidate.

**CI conclusion:** Push CI is verified successful; PR CI is an outstanding evidence gap. It is not correct to report all CI as PASS for this exact target.

## 7. Findings and disposition

| Finding | Assessment | Evidence / remaining action |
|---|---|---|
| AUD-PR8-IH-01 | VERIFIED | Dedicated deletion (D) test asserts append-only rejection. |
| AUD-PR8-IH-02 | PARTIALLY VERIFIED | Required negative tests mostly exist; add top-level non-object payload test and strengthen field-type assertions. |
| AUD-PR8-IH-03 | PARTIALLY VERIFIED | Checkpoint records approval, parser hardening, tests and prior CI, but omits exact Head be24c050... and Push CI #456; PR CI is not yet available. |

### Final disposition: INCONCLUSIVE

The parser implementation is fail-closed for the required malformed input classes, the targeted incremental diff is limited to the three expected files, the deletion test is present, and the historical report / A11 / A12 / trusted Base manifest integrity checks match their pins.

However, the exact target lacks PR CI evidence, and the checkpoint does not yet record the current exact-Head validation. In addition, a direct top-level non-object parser test and stronger field-type assertions remain absent. Under the stated disposition rules, the audit cannot issue PASS or close all findings based on Push CI alone.

This is not a finding that the parser implementation is known to be exploitable. It is an evidence and regression-coverage limitation. PR #8 remains Open / Not Merged. This audit does not approve merge and does not assess B1 implementation readiness. Project Owner retains final acceptance and merge authority.

## 8. Build Chat follow-up required

1. Add direct parameterized tests for top-level non-object payloads (at minimum list, string, and null).
2. Strengthen malformed-field tests to assert ValueError and match the specific field-type error for each field.
3. Append a dated checkpoint entry recording exact candidate be24c050..., Push CI #456, 119 passed, and that PR CI for this exact SHA was not yet available at audit time.
4. Investigate why no PR-event workflow run/check exists for the exact Head. Ensure the required PR workflow executes against this same SHA; do not substitute Push CI or old PR CI #450.
5. Provide Audit Chat a new exact Base/Head pair after remediation and CI completion.

Do not change Owner decisions, the trusted Base manifest, historical report, A11/A12, strategy, parameters, or unrelated governance. Do not weaken immutable-history enforcement or merge PR #8.
