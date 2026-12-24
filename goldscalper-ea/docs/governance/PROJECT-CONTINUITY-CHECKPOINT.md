# GoldScalper EA — Project Continuity Checkpoint

**Checkpoint date:** 2026-12-24  
**Purpose:** Single continuity reference for every new ChatGPT conversation about GoldScalper EA.  
**Repository:** https://github.com/yudhaforex88-cmyk/goldscalper-ea

> Start every new project conversation by reading this checkpoint, then verify the live GitHub state (PR HEAD, CI, branch protection, reviews) before making recommendations or changes. This checkpoint is a decision baseline, not a substitute for live verification.

## 1. Canonical repository baseline

| Item | Canonical value |
|---|---|
| Active documentation remediation PR | PR #8 (Draft; independent audit at prior HEAD returned FAIL; remediation in progress) |
| PR #8 branch | `docs/b1-account-clock-design` |
| PR #8 audited HEAD before remediation | `20cbfd1a4a26e84ee1b238c1951b01aa9eb07d791d564d512b7fcf76b33a23e4` (audit scope only; fetch live HEAD before use) |
| PR #8 base | `docs/g22-document-control` (PR #7 head) |
| PR #8 status | Open / Draft / NOT approved for merge; independent re-audit pending |
| Parent governance PR | PR #7: Open / Draft / NOT merged; re-audit PR #7 against its updated HEAD after PR #8 merge |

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

Until all gates are closed: keep PR #5, #6, #7 and #8 Draft / unmerged. PR #8 must close findings F-01 through F-13 (or record an explicit Owner disposition where applicable), pass CI on its final exact HEAD, and receive independent re-audit approval before merge. After PR #8 merges into PR #7's head branch, re-audit PR #7 against its new exact HEAD; prior PR #7 audit results do not transfer automatically.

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


## 8. Owner architecture decision — cross-broker portability (2026-12-24)

**ARCH-01 / ADR-002-A08 — APPROVED AND INCORPORATED.**

The Project Owner approved that GoldScalper EA is intended for supported MetaTrader 5 brokers. Exness is only a sample development, smoke-test, and evidence environment; it is not a required broker identity or universal behavior model.

Binding rules:
- Broker identity, historical server-time/DST policy, logical-symbol mapping, active symbol/account specifications, sessions, and dated schedule exceptions must be read at runtime or supplied through validated, versioned broker profiles.
- Broker profiles are data/adapters, not branches in the strategy rules. A profile cannot override Owner-approved strategy policy.
- Unknown, stale, partial, or conflicting required metadata must not be replaced with Exness values. Block dependent new exposure; preserve safe protective management of existing EA-owned positions.
- B1 must pass cross-broker acceptance tests; Exness-only smoke testing is not sufficient.

Normative incorporation: ADR-002 §3.4, §9 (B1), §10 and docs/amendments/ADR-002-A08-cross-broker-portability.md.

**Updated decision status (2026-12-24):** G-02 is incorporated through A09. G-06 is incorporated through A10/A11: weekday-only London/New York union; absolute gold spread cap 0.30 USD/troy oz after quote-currency and mass-unit normalization; relative `<= 0.25 ATR_M5` only when G-01 is valid; projected margin level `>= 300%`, with `OrderCheck()==true` and retcode 0. G-21 is incorporated through A09/A11: earlier pre-break entry/fill block, validated holiday/early-close handling, 24/7 symbol Owner-policy gate, hold block through interruption, and DAILY_FLATTEN closes net-loss or UNKNOWN. G-01 remains independently OPEN. B1 source implementation is gated by PR #8 independent re-audit/acceptance/merge and reconciliation of the implementation plan.
## 9. Owner strategy decisions — G-02, G-06, G-21 (A09–A11; 2026-12-24)

- **G-02:** APPROVED AND INCORPORATED. UTC trading-day basis; 00:00:00 UTC inclusive; validated historical broker time profiles; swap rollover is separate.
- **G-06:** APPROVED AND INCORPORATED through A10/A11. London/New York weekday union session. Normalize every supported gold symbol's spread by quote currency and mass unit to USD/troy oz before applying the 0.30 cap; derive points dynamically. Relative spread <= 0.25 ATR_M5 only when G-01 is valid; projected margin_level >= 300%, with OrderCheck true and retcode 0; invalid conversion/ATR/metadata => UNKNOWN and block new exposure.
- **G-21:** APPROVED AND INCORPORATED through A09/A11. Block all new OP1 entries and pending fills at the earlier of Friday 19:00 UTC or 60 minutes before the validated final session close before a weekly/holiday interruption; cancel OP2/OP3 before same-tick fill; flatten only EA-owned active-symbol positions 60 minutes before that close. Friday CLOSED and dated early close use the last validated session; continuous/24-7 symbols require a separate Owner weekly-break policy. Hold block until next validated weekly open. DAILY_FLATTEN closes net P/L < 0 or UNKNOWN; unassignable/incomplete costs => UNKNOWN.
- **Implementation gate:** G-02/G-06/G-21 Owner decision gates are incorporated through A09/A10/A11. B1 source implementation begins only after PR #8 is independently re-audited, accepted/merged and the implementation plan is reconciled. PR #8 remains Draft pending review. CI is not MT5 runtime or Strategy Tester evidence.


## 10. Engineering Foundation Status

- PR #8 documentation remediation: **IN PROGRESS / DRAFT**. Independent audit at pre-remediation HEAD `20cbfd1a...` returned FAIL. Owner approved F-01/F-02/F-03/F-06/F-08 on 2026-12-24; decisions are recorded and incorporated through A11.
- Pre-checkpoint live snapshot: PR #8 head `2d1f468a3cbe806b42ebea9b3a7848b501b47986c8d09b80a631430b0c0c0739`; push run #378 and PR run #379 were running/pending at checkpoint edit time. Fetch live status before relying on these values.
- Earlier remediation CI runs #373/#374 were SUCCESS for the then-current pre-appendix head; later documentation commits require their own exact-HEAD CI.
- The PR diff is documentation-only: 15 documentation files; no `.mq5` or `.mqh` files changed. The locked parameter inventory v0.1 baseline is unchanged; separate status addendum added.
- Independent re-audit, non-author review approval, and branch protection/required-check verification remain mandatory.

## 11. Trading Strategy Implementation Status

**INCOMPLETE / SKELETON.** B1 source implementation has not started and remains gated on PR #8 re-audit/acceptance/merge plus reconciliation of the implementation plan. G-01 ATR definition remains OPEN and gates activation of ATR-relative spread. CI/documentation acceptance does not prove MetaEditor compile, MT5 runtime, Strategy Tester, cross-broker operation or trading readiness.