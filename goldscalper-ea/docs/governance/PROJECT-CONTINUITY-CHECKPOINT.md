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
5. Keep architecture/ADR/coding remediation work separate from technical audit. ChatGPT Audit Chat reports exact-SHA findings; implementation changes follow approved Owner disposition.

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
2. **Technical audit:** ChatGPT Audit Chat re-audits exact current PR #7 HEAD, initially `976f828b...`. Review all DOC-01 through DOC-10 findings, especially T5 and T7. Do not reuse prior audit disposition for a different HEAD.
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

## 7. Trading strategy implementation — separate critical workstream

**Project Owner confirmation (2026-12-23): The trading-strategy layer is still skeleton code.** The existence of the B0 engineering foundation, parameter identity/hash controls, CSV telemetry, documentation, CI, or successful compile checks must not be represented as a completed trading strategy or a trade-ready EA.

Track two independent workstreams and report their status separately:

### A. Engineering foundation and governance
Includes repository structure, parameter contract/hash, source/include integrity, CSV schema and telemetry, documentation ownership, CI/lint, audit controls, MetaEditor compilation, and MT5 integration evidence.

### B. Trading strategy specification and implementation
The actual trading logic remains unfinished and must be treated as a first-class project workstream. It requires, at minimum, explicit specification and implementation status for:
- Market/context and zone detection.
- Setup qualification and entry-signal construction.
- Entry authorization and trade/risk gates.
- Position sizing and exposure limits.
- Order submission, execution-state handling, and recovery from failures.
- Open-position, basket, and trade lifecycle management.
- Exit conditions, protective management, and close execution.

This list is a work breakdown, **not an assertion that each named module has been inspected or that its detailed strategy rules are already approved**. Verify the current source tree and canonical strategy decisions before assigning module-level status. Do not invent missing entry/exit rules to fill skeleton implementations.

### Strategy governance rules

1. No strategy rule, default, parameter value, optimizer range/step, or previously OPEN decision may be changed or silently approved. Obtain explicit Project Owner disposition through the applicable ADR/specification process.
2. For each strategy component, maintain traceability from approved requirement/specification → ADR or decision record → implementation → unit/integration tests → MT5 Strategy Tester evidence → forward/demo validation where applicable.
3. A placeholder, stub, no-op, hard-coded demonstration path, or compile-only implementation must be labelled **SKELETON / NOT IMPLEMENTED**, not complete.
4. CI, Python tests, include lint, parameter-hash parity, and MetaEditor compilation are necessary engineering evidence where applicable; none alone proves strategy correctness, profitable behavior, or live-trading readiness.
5. Do not declare the EA strategy-complete or ready for live deployment until strategy specifications, implementation, risk controls, test coverage, Strategy Tester validation, and required operational validation have been reviewed and accepted.
6. Architecture/governance work may continue, but it must not obscure or substitute for strategy implementation progress.

### Required status reporting

Every project status report and future continuity update must include two distinct headings:
- **Engineering Foundation Status**
- **Trading Strategy Implementation Status**

The strategy section must identify what is specified, approved, implemented, tested, still skeleton, and blocked by unresolved Owner decisions. Do not infer completion from PR status.

**Current disposition:** Trading Strategy Implementation = **INCOMPLETE / SKELETON** per Project Owner confirmation. Detailed per-module inventory and implementation plan remain to be verified against the current repository and approved strategy decisions.

## 8. Governance update — GOV-01 Revised (2026-12-26)

**Current review model:** Owner-Led Review. The Project Owner confirmed that the project operates without an external review team. A non-author human approval is therefore not a mandatory merge gate. The controlling policy is [Owner-Led Review Policy](owner-led-review-policy.md).

Mandatory controls remain exact Base/Head SHA review, complete diff/scope verification, applicable exact-Head CI success, ChatGPT technical audit against approved requirements, documented blocking/residual findings, explicit Owner acceptance, and separate explicit Owner merge authorization. ChatGPT is not a GitHub human reviewer and must not submit or represent a human APPROVE review.

This decision supersedes the non-author approval requirement in the historical T7/branch-protection text in §3 and the earlier startup/acceptance sequence wherever they conflict. Historical statements remain preserved as checkpoint history. GOV-01 Revised became incorporated into the governance base when PR #10 merged on 2026-12-26. Apply the Owner-Led Review Policy to subsequent PR decisions; GitHub administrative settings are a separate control and remain UNVERIFIED until inspected directly.

No existing PR is automatically accepted or merged by this policy. PR-specific technical findings and evidence requirements remain active. The engineering foundation and trading strategy implementation must continue to be reported separately.


## 9. Current continuity overlay — post GOV-01 merge (2026-12-26)

**This section is the current operational overlay and takes precedence over older snapshot statuses above wherever they conflict.** Older sections remain as historical context; do not interpret their PR #7-era status or old mandatory-review language as current.

### 9.1 Governance baseline

- GOV-01 Revised / Owner-Led Review Policy was merged into `docs/g22-document-control` through PR #10.
- PR #10: CLOSED / MERGED on 2026-12-26.
- PR #10 head reviewed by CI: `f15422348f35ca33d5c8e7a04045dd540752f358fbf5f7fd451e745132a45374`.
- Merge commit: `1c210dcbc0613b675a144d70f3c09fd5fd38e55797ae1792bac946ff7f720fb2`.
- The non-author human approval is no longer a mandatory universal merge gate. Do not request it solely to satisfy the superseded policy.
- Mandatory controls remain exact Base/Head SHA and full-diff review, applicable exact-Head CI, ChatGPT technical audit, explicit Owner acceptance, and separate explicit Owner merge authorization.
- ChatGPT Audit Chat is not a GitHub human reviewer and must not submit or claim a formal APPROVE review.
- Branch protection/ruleset settings, including required CI checks and force-push/deletion restrictions, remain **UNVERIFIED**. The policy's incorporation does not prove administrative settings were configured.

### 9.2 Current PR register — last verified 2026-12-26

| PR | Purpose | Verified state | Current handling |
|---|---|---|---|
| #8 | B1 Account & Clock design / Owner decision pack | OPEN / NOT MERGED; latest audit disposition INCONCLUSIVE; mergeable=false at last check | DO NOT MERGE. Resolve exact-Head CI/audit and residual governance gates; retain PR-specific findings. |
| #9 | GitHub Linguist MQL5 classification | OPEN / NOT MERGED; head `f03550db41cc98ee2768c178d1a0076383e78c126b93c4209216688d4fb6ecf9`; exact-Head PR CI run #460 SUCCESS | Recheck against the current base after PR #10 merge; bot comments are not human approvals, and no human approval is required solely under GOV-01 Revised. |
| #10 | GOV-01 Revised — Owner-Led Review Policy | CLOSED / MERGED | Incorporated in merge commit `1c210dcbc0613b675a144d70f3c09fd5fd38e55797ae1792bac946ff7f720fb2`. |

PR status and CI are volatile. At every new session, fetch the live PR, exact Base/Head SHA, complete changed-file list, and exact-Head CI before acting. This table is a dated checkpoint, not a substitute for live verification.

### 9.3 Workflow rules now in force

1. **Build Chat:** implementation, tests, PR coordination, and repository-wide documentation synchronization.
2. **Audit Chat:** exact-SHA technical audit; may publish append-only audit-report documentation only. It remains prohibited from changing source, strategy, parameters, ADR/spec/governance decisions, branches, PR state, or merge status.
3. **Project Owner:** sole authority for strategy decisions, risk acceptance, final PR acceptance, and explicit merge authorization.
4. Do not equate CI success or GitHub's "Ready to merge" status with Owner acceptance.
5. Do not equate CI/static checks with MetaEditor compilation, MT5 runtime, Strategy Tester, forward/demo validation, or strategy correctness.
6. Preserve all historical audit reports and evidence under `docs/audit/**` as append-only.

### 9.4 Required startup protocol

1. Read this checkpoint and the controlling [Owner-Led Review Policy](owner-led-review-policy.md).
2. Fetch live status and exact Base/Head SHA for all active PRs, currently #8 and #9.
3. Inspect complete changed-file lists/diffs and applicable exact-Head CI.
4. Check current audit report/disposition for the exact HEAD; re-audit material changes.
5. Treat GitHub administrative branch protection as UNVERIFIED until directly inspected.
6. State Engineering Foundation Status and Trading Strategy Implementation Status separately.
7. Do not merge or change strategy without explicit Project Owner authorization.

**Checkpoint update record:** PR #10 merge and current PR register recorded 2026-12-26. This continuity file is living governance documentation; historical audit/evidence files remain immutable.

## 10. PR #8 B1 Account & Clock continuity overlay — post GOV-01 baseline (2026-12-26)

This section preserves the B1 workstream context while the governance baseline above remains authoritative for review and acceptance policy.

### 10.1 Exact reconciliation starting point

- Governance Base: `41bd92fc734b784ff69c77f5ed356a0123b447aec01ebabc961ce728a59e112a` on `docs/g22-document-control`.
- PR #8 Head before synchronization: `62b72cc4f178b2f0c985f1193c4168c8a5076dfaca38395c050d680b23b0b59f` on `docs/b1-account-clock-design`.
- PR #8 remains OPEN / NOT MERGED / BLOCKED. This record does not authorize merge or Owner acceptance.
- PR #8 is documentation/design scope. No MQL5 source, strategy implementation, locked parameter inventory v0.1, optimizer ranges/steps, or CSV schema changes are authorized by this remediation.
- B1 specification: `docs/superpowers/specs/2026-12-24-b1-account-clock-specification.md`; related amendments A08–A12 remain the decision/evidence records.

### 10.2 Owner-approved B1 decisions retained

- **ARCH-01 / A08 — cross-broker portability:** supported MT5 brokers are in scope; Exness is a sample development/testing profile only. Broker identity, server-time/DST, symbol/account specifications, sessions, holidays, and schedules are runtime facts or validated versioned profiles. Unknown, stale, or conflicting required metadata blocks dependent new exposure while preserving protective management.
- **G-02 / A09 — UTC trading day:** EA trading-day basis is UTC, with an inclusive 00:00:00 UTC boundary. Historical server-time/DST conversion requires validated versioned profiles. Swap rollover is separate from the EA trading-day key and counters.
- **G-06 / A10–A11 — sessions, spread, and margin:** London 08:00–17:00 Europe/London and New York 08:00–17:00 America/New_York, weekday-only union semantics with independent DST. Absolute spread cap is 0.30 USD per troy ounce after quote-currency and price-mass-unit normalization. Relative spread is (Ask-Bid)/ATR_M5 <= 0.25, gated by G-01 validity. Projected margin level is >= 300%, with OrderCheck true and retcode 0. Unknown required metadata blocks new exposure.
- **G-21 / A09–A11 — weekly interruption:** block entries and pending fills at the earlier of Friday 19:00 UTC or 60 minutes before the validated final session close preceding a weekly interruption. Cancel virtual OP2/OP3 before same-tick fill; flatten only GoldScalper-owned positions as specified by the approved policy. Unknown schedules block exposure; do not invent close times. Continuous/24-7 symbols require a separate Owner policy.
- **A12 — netting ownership and whole-OP lifecycle P/L:** retain the Owner-approved controls recorded in the amendment and corresponding audit/decision records. This checkpoint does not restate or modify A12 policy.

### 10.3 Immutable audit and CI boundaries

- All historical files under `docs/audit/**` remain append-only. Existing audit reports are retained byte-for-byte; this synchronization adds no edits to prior reports.
- Trusted Base manifest and immutable-history enforcement in `scripts/lint_docs.py` remain mandatory. Candidate working-tree content must not authorize its own historical exceptions.
- Exact-Head push CI and exact-Head pull_request CI are separate evidence requirements. A push run does not substitute for PR-event validation.
- At reconciliation start Head `62b72cc4f178b2f0c985f1193c4168c8a5076dfaca38395c050d680b23b0b59f`, push CI run #459 (run ID `51821370606`) was SUCCESS. No pull_request workflow run was found for that exact Head; the PR-event evidence gate remains OPEN.
- CI/static checks do not establish MetaEditor compilation, MT5 runtime, Strategy Tester, cross-broker runtime, profitability, or live-trading readiness.

### 10.4 Current handling

PR #8 remains unmerged until governance synchronization, complete changed-file scope verification, genuine exact-Head push and pull_request CI, exact-SHA Audit Chat re-review, explicit Project Owner acceptance, and separate merge authorization are complete. PR #9 is separate and is not changed by this section.

## 11. PR #8 post-GOV-01 CI refresh record — 2026-12-26

### 11.1 First synchronized merge commit

- Governance Base: `41bd92fc734b784ff69c77f5ed356a0123b447aec01ebabc961ce728a59e112a`.
- First synchronized PR Head: `0711ccff603e71d8e80401ea9d9f1aa30421df14c988f4c667aec60f438ec4c4`.
- Push CI #491, run ID `51885889385`: **FAIL** at immutable-history lint. The log reports `goldscalper-ea/docs/audit/legacy-history-exceptions-2026-12-25.json: audit/evidence path was added more than once`.
- The push workflow used `BEFORE_SHA=62b72cc4f178b2f0c985f1193c4168c8a5076dfaca38395c050d680b23b0b59f`, so its history scan included commits brought in from the updated governance Base.
- Pull Request CI #492, run ID `51885894209`: **SUCCESS** on the same exact Head. Documentation lint passed; MQL5 include lint scanned 28 source files; pytest reported 122 passed.
- The PR-event run is genuine and distinct from the push run. Its success does not erase the push failure.

### 11.2 Follow-up validation

The push-only failure is being investigated as a baseline-transition/history-range discrepancy. Do not weaken trusted-Base loading, immutable-history enforcement, or regression tests to bypass it. A subsequent checkpoint-only commit is used to refresh the push event with the synchronized merge commit as its BEFORE_SHA baseline. The next exact-Head push result must be inspected before classifying this issue as resolved.

PR #8 remains OPEN / NOT MERGED / BLOCKED until both required event types pass on the same final exact Head, Audit Chat re-review is complete, and the Project Owner separately accepts and authorizes any merge.

### 11.3 Exact-Head CI evidence and Audit Chat disposition — 2026-12-26

**Audit target Base:** `41bd92fc734b784ff69c77f5ed356a0123b447aec01ebabc961ce728a59e112a` (`docs/g22-document-control`).  
**Audit target final Head:** `15aa39ab0955058f99fdf957beacbb058dc213189c4c3207b312251d9b7cae77` (`docs/b1-account-clock-design`).

| Event | Run | Run ID | Exact Head | Result |
|---|---:|---:|---|---|
| `push` | #493 | `51886006506` | `15aa39ab0955058f99fdf957beacbb058dc213189c4c3207b312251d9b7cae77` | **SUCCESS** |
| `pull_request` | #494 | `51886012933` | `15aa39ab0955058f99fdf957beacbb058dc213189c4c3207b312251d9b7cae77` | **SUCCESS** |

Both genuine GitHub Actions events completed successfully on the same exact Head. Each run verified MQL5 include lint across **28 source files**, documentation and immutable-history lint **PASS**, and pytest **122 passed**. These results are repository CI evidence only.

Push CI #491 (run ID `51885889385`) remains recorded as a historical failure on the earlier synchronized Head; it is not erased or rewritten. Pull Request CI #492 (run ID `51885894209`) succeeded on that earlier Head. The final exact-Head CI gate is satisfied by the matching successful #493 push and #494 pull_request runs on `15aa39ab...`.

Audit Chat performed a full exact-SHA re-review against the Base and Head above and returned **VERIFIED WITH TWO OPEN LOW-SEVERITY FINDINGS**:
- **AUD-PR8-GOV-02 — Checkpoint CI freshness:** addressed by this append-only §11.3 record.
- **AUD-PR8-GOV-03 — PR description synchronization:** addressed by the corresponding PR #8 description update.

This entry does not claim that the follow-up documentation changes have been audited; their resulting commit has a new Head and requires fresh exact-Head CI and Audit Chat re-review. Preserve §§11.1 and 11.2 as historical evidence; do not rewrite them.

**Not verified:** MetaEditor compilation, MT5 runtime, Strategy Tester, and cross-broker runtime remain **NOT VERIFIED**. CI success does not establish any of those results, strategy correctness, profitability, or live-trading readiness.

PR #8 remains OPEN / NOT MERGED. Project Owner acceptance and separate explicit merge authorization remain distinct mandatory gates under GOV-01 Revised Owner-Led Review. A non-author human approval is not a universal mandatory gate. ChatGPT Audit Chat is not a GitHub human reviewer and must not submit or represent a formal GitHub APPROVE review.
