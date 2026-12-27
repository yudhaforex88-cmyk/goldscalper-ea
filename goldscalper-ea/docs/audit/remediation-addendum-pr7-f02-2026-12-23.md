# Remediation Addendum — PR #7 F-02 Audit History Protection

**Date:** 2026-12-23  
**Repository:** `yudhaforex88-cmyk/goldscalper-ea`  
**PR:** #7 — Document Ownership & Synchronization  
**Independent audit source:** user-supplied `Laporan Audit Independen PR #7 — Document Ownership & Synchronization` and accompanying evidence  
**Audited historical HEAD:** `d499fcaebeab2d05c6b28192cf17e43a156f5013ddddabd2d5e22dad4b80e4c6`

## 1. Disposition

**F-02 remains OPEN / PARTIALLY REMEDIATED.**

This addendum records a targeted fix for the commit-history bypass demonstrated by test T5. It does not supersede or edit the independent audit report. The repository-level enforcement needed to prevent T7 remains an Owner-side settings gate.

## 2. Implemented remediation

Implementation commit: `dbbb9c7bac03930297df329a61777d0caaed0a6d9c732d4882fc99a9f5924132`

Files changed:

- `goldscalper-ea/scripts/lint_docs.py`
- `goldscalper-ea/tests/python/test_lint_docs.py`

The linter now examines commit-by-commit changes in the audit-history range, rather than relying only on the final base-to-HEAD diff. A newly added path under `docs/audit/**` is permitted once. If a later commit modifies or deletes that newly added path, the linter reports an append-only violation. The scan includes commits reachable through merged side histories and compares each commit with its first parent.

For the initial rollout, the policy baseline is pinned to synchronized PR #7 HEAD `fefcd7b0f18208f6efddc48be70dfdce80ee023bef4e38594a8cc5db770d7c7b`. This excludes pre-policy development commits while applying the new commit-history rule to subsequent changes. Where the trusted base already contains the linter, the trusted base is used instead.

Two regression tests were added:

- A new audit/evidence file committed once is allowed.
- A newly added evidence file modified in a later commit is blocked.

Existing trusted-base allowlist checks and exact-byte restoration behavior remain in place.

## 3. CI evidence for the implementation commit

Exact implementation HEAD: `dbbb9c7bac03930297df329a61777d0caaed0a6d9c732d4882fc99a9f5924132`

GitHub Actions run #328 / ID `51263092902`:

- Workflow conclusion: **SUCCESS**
- Documentation lint: **PASS**
- MQL5 include dependency lint: **PASS** — 28 source files scanned
- Python tests: **89 passed**
- Regression tests include the T5 add-then-modify scenario.

Run URL: https://github.com/yudhaforex88-cmyk/goldscalper-ea/actions/runs/51263092902

This CI run is not MetaEditor compilation or MT5 runtime evidence.

## 4. Remaining F-02 gate — T7 and repository enforcement

The latest repository settings inspection found:

- Target branch `fix/g22-independent-review-remediation`: not protected.
- `main`: not protected.
- Required status checks: not enabled on the inspected target branch.
- `.github/CODEOWNERS` exists on the PR #7 head, but is not yet present in the target branch. It therefore cannot be relied upon to enforce Code Owner review for this PR itself.

The T7 scenario (weakening the linter in the same PR) cannot be secured by the linter alone because the candidate PR can change the code that performs the check. Repository enforcement is required.

Before F-02 can be closed, the Project Owner must configure and verify, at minimum, the PR #7 target branch rule:

1. Require pull requests before merging.
2. Require at least one approving review from a non-author.
3. Dismiss stale approvals when new commits are pushed.
4. Require the CI status check for the workflow job.
5. Do not allow routine administrator/bypass merging around these requirements.

After the CODEOWNERS file is present in the target branch, enable Require review from Code Owners for subsequent protected branches and ensure at least one non-author maintainer/auditor can satisfy the critical-path review.

The GitHub integration used for this remediation exposed branch-protection reads but not a branch-protection update action. No repository setting change is claimed.

## 5. Scope boundary

No trading strategy, strategy default, optimized parameter, optimizer range/step, parameter-hash contract, CSV schema, or MQL5 runtime source was changed by this F-02 remediation.

**Final disposition:** T5 is remediated and CI-verified on the implementation commit. T7 and branch-protection enforcement remain OPEN. Keep PR #7 Draft and do not merge until the Owner-side repository rule is enabled and the exact updated HEAD receives independent re-review.
