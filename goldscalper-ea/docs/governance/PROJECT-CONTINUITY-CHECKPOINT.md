# GoldScalper EA — Project Continuity Checkpoint

**Checkpoint date:** 2026-12-23  
**Purpose:** Single continuity reference for every new ChatGPT conversation about GoldScalper EA.  
**Repository:** https://github.com/yudhaforex88-cmyk/goldscalper-ea

> Start every new project conversation by reading this checkpoint, then verify the live GitHub state (PR HEAD, CI, branch protection, reviews) before making recommendations or changes. This checkpoint is a decision baseline, not a substitute for live verification.

## 1. Canonical repository baseline

| Item | Canonical value |
|---|---|
| Active governance PR | PR #7 |
| PR #7 branch | `docs/g22-document-control` |
| PR #7 exact HEAD at checkpoint | `976f828b59ba1a60267ce75b96e69fa77690bac1fbcd977d02dc8fb79802909d` |
| PR #7 base branch | `fix/g22-independent-review-remediation` |
| PR #6 HEAD incorporated as ancestor | `7b38969dd938c597e919f9f4e67df614efb5190f1c28acb748c30fbfa19ac05d` |
| PR #7 status | Open / Draft / NOT approved for merge |

The PR #6 HEAD is an ancestor of the PR #7 checkpoint HEAD (`behind_by = 0`). Re-check the live branch before assuming this remains current.

## 2. Current decisions — do not contradict

1. PR #5, PR #6, and PR #7 remain Draft / not merged until all required gates are closed.
2. No trading strategy, strategy default, parameter value, optimizer range/step, GS-PARAM-HASH-V2 contract, or OPEN strategy decision may be changed without explicit Project Owner approval.
3. Audit reports and evidence under `docs/audit/**` are append-only. Never overwrite historical reports/evidence. Record corrections as new dated files.
4. The `docs/parameter-inventory.md` v0.1 baseline is a reference/audit snapshot, not approval of strategy values, precision, tolerances, or step-grid decisions.
5. Keep architecture/ADR/coding remediation work separate from independent audit. The independent audit team reports findings; implementation changes follow approved disposition.

## 3. F-02 — audit-history integrity

**Status: PARTIALLY REMEDIATED — NOT CLOSED.**

### Implemented

- Commit `dbbb9c7bac03930297df329a61777d0caaed0a6d9c732d4882fc99a9f5924132` updates:
  - `goldscalper-ea/scripts/lint_docs.py`
  - `goldscalper-ea/tests/python/test_lint_docs.py`
- Added commit-by-commit history validation: a newly added `docs/audit/**` file can be added once; subsequent modification/deletion in later commits is rejected.
- Added regression coverage for a valid one-time addition and the T5 add-then-modify bypass.
- Initial policy rollout baseline is pinned to synchronized PR #7 HEAD `fefcd7b0f18208f6efddc48be70dfdce80ee023bef4e38594a8cc5db770d7c7b`.

### Verified CI

- Run #328 / ID `51263092902` at implementation commit `dbbb9c7...`: SUCCESS.
- Documentation lint: PASS.
- MQL5 include dependency lint: PASS, 28 source files.
- Python tests: 89 passed.

### Remaining — T7 / repository-level protection

The latest settings inspection found the PR #7 target branch `fix/g22-independent-review-remediation` and `main` unprotected. Required status checks were not enabled. The PR #7 CODEOWNERS file is not yet in the target branch and cannot protect this PR itself.

Project Owner must configure the target branch to require:
- Pull requests before merge.
- At least one approval from a non-author.
- Dismissal of stale approvals after new commits.
- Required CI status check `python-and-source-lint`.
- No routine bypass around the protection rules.

Enable Code Owner review for subsequent protected branches after CODEOWNERS is present in the base branch and a non-author reviewer/team is assigned.

The GitHub integration used for the prior remediation could read branch protection but could not update it. Do not claim settings were changed unless re-verified.

## 4. Audit addendum and latest CI

- Immutable audit addendum: `goldscalper-ea/docs/audit/remediation-addendum-pr7-f02-2026-12-23.md`.
- Addendum commit / current PR #7 HEAD at checkpoint: `976f828b59ba1a60267ce75b96e69fa77690bac1fbcd977d02dc8fb79802909d`.
- Run #330 / ID `51263286685`: SUCCESS.
- Documentation lint: PASS.
- MQL5 include dependency lint: PASS, 28 source files scanned.
- Python tests: 89 passed.

CI does not run MetaEditor and does not prove MT5 runtime behavior.

## 5. Remaining gates and required sequence

1. **Owner:** Enable and verify branch protection on `fix/g22-independent-review-remediation` using the requirements in section 3.
2. **Independent audit:** Re-audit exact current PR #7 HEAD, initially `976f828b...`. Review all DOC-01 through DOC-10 findings, especially T5 and T7. Do not reuse prior audit acceptance for a different HEAD.
3. **MT5 validation:** Project Owner compiles exact current source/include set in MetaEditor and validates PR #6 CsvWriter / CSV schema 1.1 lifecycle, recording exact commit, SHA-256 hashes, terminal Include target, compile result, and runtime evidence.
4. **F-09 disposition:** F-09 excess-precision clarification remains PROPOSED. Obtain explicit Project Owner decision. If accepted, incorporate it into the canonical ADR/inventory documents through a separately reviewed change; implementation details do not automatically constitute normative approval.
5. **Final acceptance:** Reconcile all independent findings against exact HEAD, verify CI and repository protection, then merge only in the approved sequence.

Until all gates are closed: keep PR #5, #6, and #7 Draft / unmerged.

## 6. Next-session startup protocol

At the start of every new conversation about this project:

1. Read this checkpoint first.
2. Fetch current PR #5/#6/#7 status and exact HEADs; do not assume the checkpoint SHA is still current.
3. Check latest CI runs for the current exact HEAD.
4. Re-check target-branch protection, required status checks, and review state.
5. Ask for or retrieve the latest independent audit report if it is not already available.
6. State the current verified position and the single next action before editing files.
7. Do not start an alternative remediation path unless new evidence invalidates this checkpoint or the Project Owner explicitly changes the decision.

**Continuity rule:** This file is the canonical project handoff. Update it whenever a material decision, exact HEAD, CI result, audit disposition, or gate status changes. Historical audit/evidence files remain immutable; this continuity file is a living governance document.
