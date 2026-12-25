# Technical Follow-up Audit Report — PR #8 Immutable Audit-History Lint Remediation

**Review type:** Internal Technical Review — Exact-SHA  
**Repository:** `yudhaforex88-cmyk/goldscalper-ea`  
**Pull request:** #8 — [Open PR](https://github.com/yudhaforex88-cmyk/goldscalper-ea/pull/8)  
**Audit date:** 2026-12-25  
**Scope:** Immutable audit-history lint remediation only. This is not the B1 full technical audit.

## 1. Exact review target and branch confirmation

The branch refs were independently read before the review and rechecked immediately before report publication:

- Base branch: `docs/g22-document-control`
- Live Base HEAD: `ae207978704e97fb2fa92b0cd28292a794ecfc713a83731e37cf81c5a3cdb14b`
- Candidate branch: `docs/b1-account-clock-design`
- Candidate HEAD: `f443a991a16a36f9caaea7e4468370680fd5e02894e829698b762839eddfe1b0`
- PR event metadata Base SHA / merge-base: `3d7bf1c193992c21afb48b4eb1d128478646c29a2dfaacd7894ce3d0964f90ac`

The PR metadata Base SHA is not the live Base branch HEAD. GitHub's compare response independently identified the same merge-base `3d7bf1c...`, while the live Base ref remained `ae207978...`. The candidate and Base refs did not change during this audit. PR #8 remains Open / Ready for Review / Not Merged.

## 2. Changed-file scope and reviewed artifacts

A direct recursive Git-tree comparison of the live Base tree and candidate tree was used in addition to GitHub's three-dot compare metadata. The direct tree comparison showed 36 differing tree entries, including directory-tree entries; this PR contains broader pre-existing documentation work beyond the narrow lint remediation.

The four requested artifacts were inspected:

1. `goldscalper-ea/docs/audit/legacy-history-exceptions-2026-12-25.json` — present in trusted live Base; Git blob `ff7c7b1c7f9d870c141e7d16b3901f594e21427764b46dca14efbef08ede950d`.
2. `goldscalper-ea/scripts/lint_docs.py` — Base and candidate blob both `ab11f5ff28f63315cdf38164e928fd8e70ff6c551659e6b3be893b6bf98c4586`.
3. `goldscalper-ea/tests/python/test_lint_docs.py` — Base and candidate blob both `68dd2c3f8cc1ff53ab1710826804ab84a9a768270c53c07a48dd4109ad242a91`.
4. `goldscalper-ea/docs/governance/PROJECT-CONTINUITY-CHECKPOINT.md` — modified on candidate; Base blob `4c26ed1bbc8c8d4c837948a17c67a3e0e08ff053e89372bd3b7bcbb628dff6ba`, candidate blob `5fe2b41d7b5d6003983cc768b1bf90446bf879a0db7acd317c41bc2787f5e462`.

The trusted exception manifest is present on the live Base branch and absent from the candidate tree because its Base-side addition is after the recorded merge-base. This is not evidence that the candidate deleted it: the candidate history does not contain a deletion commit. The PR CI fetches the live Base branch and the linter reads the manifest from that trusted Base ref. The merge-base metadata must not be substituted for that live Base ref.

## 3. Technical assessment

### A. Trusted Base policy — PASS

- `load_legacy_history_exceptions(base_ref)` checks for the manifest in the supplied Base ref and reads it using `git show <base-ref>:<path>`.
- It does not read the candidate working-tree manifest as a fallback.
- If the manifest is absent from trusted Base history, it returns an empty exception map.
- `audit_history_base_ref()` uses the supplied Base ref when that ref contains the linter policy file.
- The PR CI logs show a fetch of `origin/docs/g22-document-control` followed by `lint_docs.py --base-ref origin/docs/g22-document-control`.
- Candidate self-authorization is covered by a regression test, and trusted Base precedence over candidate working-tree edits is separately covered.

The manifest in the trusted Base contains version 1 and exactly one exception for the specified historical report, with the specified initial-addition commit, the two permitted edit commits, and the pinned final SHA-256.

### B. Exact exception matching — PASS

The parser and history checker enforce:

- normalized exact path lookup;
- exact initial-addition commit match;
- exact set equality for permitted modification commit IDs;
- rejection of unlisted subsequent modifications;
- final content SHA-256 equality;
- rejection of duplicate exception paths and duplicate/conflicting permitted commit IDs;
- no exception lookup for a different report path.

The three historical commits were independently inspected:

- Initial addition: `7e85161b90282d7ab2a1b2d4c66b27983e054b0a9c78f30c2af276a786017725` — added only the specified historical report.
- Permitted edit 1: `c95dfb5c594433c227119670d5b37a95bc4cfe1ba293e0c53c43210276e0051b` — modified only that report.
- Permitted edit 2: `6eafe39500dc2527d22023c7f6f6534f6e2343a57ddc34df332117bccb0cc7e8` — modified only that report.

The final report at candidate HEAD has Git blob `6ddd478a5229e961d291a01a2b1cabed70caf674e508987125b80b53b0cac492`. Its fetched UTF-8 content was independently SHA-256 hashed and matched the trusted manifest pin exactly:

`b41ec3c429f9eb596c57faee4d7f3b2f27705d07bf697993a0bc8793c1b4c38d`.

No further report-content change is present at the reviewed candidate HEAD. The PR CI's successful immutable-history check also validates the commit-by-commit history check against the fetched live Base.

### C. Global immutable-history enforcement — PASS

- New audit/evidence files are allowed on their first addition.
- Later modifications to a newly added audit/evidence path are rejected unless that exact path and exact commit are in the trusted legacy exception.
- The exception is path-specific; unrelated audit reports do not inherit it.
- Deletions are rejected by the history checker for paths already added in the candidate range and by the protected-path check for changed audit/evidence paths.
- The legacy exception does not alter the generic allowlist or the global protected audit-path rule.
- Candidate-side policy content is not used to authorize the candidate.

The policy manifest itself is under `docs/audit/`, so later modifications/deletions are subject to the generic protected-history checks. The current Base-side manifest is retained in the trusted Base branch and is not a candidate-side deletion.

### D. Regression-test adequacy — PASS WITH LOW-COVERAGE GAPS

Existing tests cover:

- exact permitted legacy history acceptance;
- an unlisted later modification;
- incorrect final digest;
- deletion of the historical report;
- modification of an unrelated audit report;
- candidate self-authorization rejection;
- trusted Base manifest precedence over candidate working-tree edits;
- manifest modification rejection;
- ordinary new-file-once and subsequent-modification rejection.

Low-severity test-coverage gaps:

- `test_legacy_exception_manifest_cannot_be_modified_or_deleted` tests only status `M`; despite its name, it does not exercise status `D`. The implementation's protected-path logic rejects deletion, but a dedicated deletion regression assertion is absent.
- No direct parser tests exercise malformed manifest schemas, duplicate exception-path entries, duplicate permitted commit IDs, unsupported versions, or malformed field types. The parser contains checks for duplicate paths/commit IDs and invalid version/hash formats; malformed inputs generally fail closed, but these branches are not explicitly regression-tested.
- There is no dedicated test that supplies a valid exception for report A and then attempts to use it for report B. Exact dictionary-key lookup makes the implementation path-specific, but an explicit negative test would strengthen the contract.

These are test-completeness gaps, not demonstrated implementation bypasses at the reviewed SHA.

### E. Integrity — PASS

At candidate HEAD:

- Historical report Git blob: `6ddd478a5229e961d291a01a2b1cabed70caf674e508987125b80b53b0cac492` — matches expected.
- Historical report SHA-256: `b41ec3c429f9eb596c57faee4d7f3b2f27705d07bf697993a0bc8793c1b4c38d` — independently recomputed and matches.
- A11 amendment blob: `c50525cd94cc9ce315148fece8c99fff5dcad1539813aa6c3d86f76aa773973d` — matches expected.
- A12 amendment blob: `235633255df3e5b2560d5cfceddcc21c41f2c3dbc09df2ef7465a1a36bbba27c` — matches expected.

The A11/A12 references above are the immutable amendment-file blobs at candidate HEAD; they were not present at the live Base tree and therefore are not described as Base-to-Head unchanged files.

### F. Continuity checkpoint — LOW documentation freshness finding

The checkpoint's §14 records the earlier candidate `b24a7ceee125dc8ea7d9c647cf7e41c012727fe2e7514043f1b12803c53a724e` and CI runs #445/#446. The current reviewed candidate is its later descendant `f443a991...`, validated by CI #447/#448. The earlier checkpoint entry is historically accurate for its stated snapshot, but the checkpoint does not record the later exact-HEAD validation. Add a dated follow-up line/section rather than rewriting historical audit records.

## 4. CI evidence

All supplied run IDs were independently inspected:

| Run | Event | Exact SHA | Result |
|---|---|---|---|
| Push CI #440 — `51751671124` | push | `ae207978...` | SUCCESS |
| PR CI #441 — `51751677948` | pull_request | `ae207978...` | SUCCESS |
| Push CI #447 — `51752093342` | push | `f443a991...` | SUCCESS |
| PR CI #448 — `51752101895` | pull_request | `f443a991...` | SUCCESS |

The #447 and #448 job logs both show:

- Python syntax check passed;
- MQL5 include dependency lint passed (28 source files scanned);
- documentation / immutable-history / change-impact lint passed;
- automated tests: 97 passed.

The PR CI log explicitly shows the live Base branch fetch and invocation with `origin/docs/g22-document-control`. CI success is repository validation only; it does not constitute a MetaEditor compile, MT5 runtime, Strategy Tester, or cross-broker runtime result.

## 5. Findings

- **LOW — AUD-PR8-IH-01: Missing explicit manifest-deletion regression assertion.** The existing test named as covering modification/deletion only tests modification. The generic protected-path implementation rejects deletion, but the test suite should assert it directly.
- **LOW — AUD-PR8-IH-02: Missing parser-negative regression cases.** Duplicate path/commit and malformed manifest handling are implemented but not directly tested.
- **LOW — AUD-PR8-IH-03: Checkpoint lacks the latest exact-HEAD CI record.** §14 records b24a7ce and #445/#446; current f443a991 and #447/#448 are not yet recorded in the checkpoint.

No blocking defect or demonstrated bypass was identified in the immutable-history implementation at the exact reviewed Base/Head pair.

## 6. Overall disposition

**PASS WITH NON-BLOCKING FINDINGS**

The trusted Base policy, exact legacy exception matching, and global immutable-history enforcement are technically sound at the reviewed SHA. Exact historical report digest/blob and A11/A12 amendment blobs match the expected values. CI #447 and #448 validate the exact candidate HEAD with 97 passing tests.

The low findings above are recommended follow-up hardening/documentation tasks. They do not demonstrate that the current exception can authorize another path or an unlisted future edit.

This disposition is limited to immutable audit-history lint remediation. It is not the B1 full technical audit, does not close unrelated B1 gates, and is not PR approval or merge authorization. PR #8 remains Open / Not Merged. Project Owner retains final acceptance and merge authority.

## 7. Evidence links

- [PR #8](https://github.com/yudhaforex88-cmyk/goldscalper-ea/pull/8)
- [Live Base HEAD](https://github.com/yudhaforex88-cmyk/goldscalper-ea/commit/ae207978704e97fb2fa92b0cd28292a794ecfc713a83731e37cf81c5a3cdb14b)
- [Candidate HEAD](https://github.com/yudhaforex88-cmyk/goldscalper-ea/commit/f443a991a16a36f9caaea7e4468370680fd5e02894e829698b762839eddfe1b0)
- [Initial historical report commit](https://github.com/yudhaforex88-cmyk/goldscalper-ea/commit/7e85161b90282d7ab2a1b2d4c66b27983e054b0a9c78f30c2af276a786017725)
- [Permitted historical edit 1](https://github.com/yudhaforex88-cmyk/goldscalper-ea/commit/c95dfb5c594433c227119670d5b37a95bc4cfe1ba293e0c53c43210276e0051b)
- [Permitted historical edit 2](https://github.com/yudhaforex88-cmyk/goldscalper-ea/commit/6eafe39500dc2527d22023c7f6f6534f6e2343a57ddc34df332117bccb0cc7e8)
- [Push CI #447](https://github.com/yudhaforex88-cmyk/goldscalper-ea/actions/runs/51752093342)
- [PR CI #448](https://github.com/yudhaforex88-cmyk/goldscalper-ea/actions/runs/51752101895)
