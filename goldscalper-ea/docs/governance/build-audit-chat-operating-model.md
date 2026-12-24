# Build–Audit Chat Operating Model — GoldScalper EA

**Status:** OWNER-APPROVED — 2026-12-24. Governance and review workflow only; no strategy, parameter, risk threshold, or runtime behavior is approved or changed here.
**Repository:** `yudhaforex88-cmyk/goldscalper-ea`
**Policy owner:** Project Owner.
**Canonical role/RACI source:** [Project Roles and Workflow](project-roles-and-workflow.md).
**Document-control source:** [Document Control and Source of Truth](document-control-and-source-of-truth.md).

## 1. Purpose and decision

On 2026-12-24, the Project Owner approved a two-chat operating model for GoldScalper EA:

1. **Build Chat — Build & Development:** architecture coordination, specification, implementation, tests, documentation, GitHub changes, and remediation.
2. **Audit Chat — Technical Audit & Review:** read-only technical review of a named repository snapshot and verification of remediation.

The Project Owner remains the sole authority for strategy decisions, policy changes, risk acceptance, project acceptance, merge, and release.

This model replaces the requirement to wait for an external AI auditor as a mandatory project workflow gate. Existing external audit reports, including the Claude report for PR #8, remain historical evidence and are not deleted or rewritten. Their findings must still be evaluated against the current repository state.

## 2. Important independence boundary

Build Chat and Audit Chat are separated by conversation context, responsibilities, and write permissions. They may still use the same ChatGPT service/model family and therefore **must not be described as an external, third-party, or organizationally independent audit**.

Use the label **Internal Technical Review — Two-Chat Separation** in reports and PR notes. Do not use “Independent Audit” for a review performed by ChatGPT Audit Chat.

To reduce review anchoring:
- Audit Chat should perform its initial pass from the repository, ADR/specification, exact diff, and test evidence without being shown Build Chat's conclusion or a prior auditor's verdict.
- After the initial pass is recorded, prior audit reports and Build Chat's handoff may be supplied as additional coverage checklists.
- Every report must identify what was actually inspected and what was not available.

An external reviewer may still be engaged optionally. Their participation is not required by this two-chat workflow unless the Project Owner or repository-level branch rules explicitly require it.

## 3. Chat 1 — Build & Development

**Role:** Architecture & Implementation Coordinator / Build Chat.

Responsibilities:
- Read this checkpoint and verify live GitHub state before acting.
- Maintain ADRs, amendments, specifications, implementation plans, roadmap, and document synchronization.
- Implement only approved specifications and Owner decisions.
- Create bounded branches, commits, pull requests, tests, and implementation evidence when authorized and supported by available tools.
- Keep strategy decisions, parameter baselines, schema semantics, and locked architecture unchanged unless the Owner approves the exact change.
- Prepare a complete audit handoff for each reviewable PR or milestone.
- Receive Audit Chat findings, verify them against the repository, and remediate valid findings.
- Run or request CI/tests where available and distinguish those results from MetaEditor, MT5 runtime, Strategy Tester, and forward/demo evidence.

Restrictions:
- Do not self-certify the same change as audited.
- Do not label Build Chat's own review as Audit Chat review.
- Do not change an Owner-controlled decision based solely on an audit recommendation.
- Do not claim a test was run when only its workflow or source was inspected.

## 4. Chat 2 — Technical Audit & Review

**Role:** Technical Reviewer / Audit Chat.

Audit Chat is read-only with respect to the repository and GitHub project state.

Allowed:
- Read branches, commits, PR metadata, changed files, diffs, source, ADRs, specifications, tests, CI runs, and available evidence.
- Analyze code paths and derive counterexamples from inspected source.
- Reproduce checks only where an execution environment/tool is actually available; report command and result.
- Produce findings, test recommendations, and a technical acceptance assessment.

Not allowed:
- Create or update files, blobs, trees, commits, branches, tags, or releases.
- Push code or change PR title/body/status.
- Submit, approve, dismiss, or resolve GitHub review comments/threads.
- Merge or close PRs.
- Modify ADRs, strategy decisions, parameter baselines, tests, or source.
- Present a recommendation as an Owner decision.

Audit Chat is not a substitute for the Project Owner and cannot grant project acceptance. It also cannot create a formal GitHub approval from a different reviewer identity.

## 5. Required audit scope

Select only the layers relevant to the PR or milestone, and explicitly list exclusions.

| Layer | Review focus | Minimum evidence |
|---|---|---|
| A1 — Governance & Architecture | Approved ADR/spec alignment, decision ownership, dependencies, document consistency, change scope | Exact source documents, commit history, PR diff |
| A2 — MQL5 Static Review | Event lifecycle, state transitions, data types, broker/account/symbol handling, position ownership, execution and protection paths, error handling, resources | Source files at exact HEAD, file/line references, counterexamples |
| A3 — Tests & CI | Test validity, edge cases, regression coverage, lint, exact-HEAD workflow status | Test sources, commands/results, CI run IDs and commit SHA |
| A4 — MT5 Validation | MetaEditor compile, runtime, Strategy Tester, order/position behavior, broker compatibility | Owner/operator-provided logs, terminal/editor build, inputs, source hash |
| A5 — Release Readiness | Finding disposition, required checks, branch state, Owner decisions, acceptance evidence | PR metadata, reviews/checks, current checkpoint, Owner disposition |

MQL5 checks should consider, when relevant: symbol point/tick size/digits, volume min/max/step, stop/freeze levels, account hedging/netting, Magic Number and EA ownership, UTC/server time/DST, pending orders and fills, OrderCheck/OrderSend retcodes, spread and margin, indicator handles/buffers, retry/recovery, CSV lifecycle, and Strategy Tester determinism.

## 6. Exact-HEAD handoff contract

Build Chat must provide the following information. Audit Chat must independently confirm the repository values instead of trusting the handoff blindly.

```text
Repository:
PR / issue:
Base branch:
Base SHA:
Head branch:
Head SHA:
Audit scope:
Changed files:
Normative ADR/specification:
Acceptance criteria:
CI run IDs and conclusions:
Local test commands/results:
MT5 evidence references (or NOT AVAILABLE):
Known limitations:
Previously open findings to re-check:
Owner decisions required:
```

Do not begin a review when the target HEAD is ambiguous. Resolve the exact commit first. A report applies only to the SHA it names.

## 7. Finding format and disposition vocabulary

Every finding must include:
- Stable Finding ID.
- Severity: Critical / High / Medium / Low.
- Classification: Verified fact / Inference / Proposal.
- Exact file path and line/section (or test/CI reference).
- Expected behavior from the currently approved ADR/spec.
- Actual behavior and supporting evidence/counterexample.
- Impact and affected workstream/gate.
- Minimal recommendation.
- Whether an Owner decision is required.
- Test or evidence required to close the finding.

Use these dispositions consistently:
- **OPEN:** not resolved or not yet reviewed to closure.
- **FIXED:** Build Chat reports a change; not yet verified by Audit Chat.
- **VERIFIED:** Audit Chat inspected the new exact SHA and found the acceptance criteria satisfied.
- **ACCEPTED RISK:** the Project Owner explicitly accepts the named risk; preserve the rationale and scope.
- **FALSE POSITIVE:** evidence does not support the finding; include the reasoning.
- **NOT TESTED:** required test/evidence was not run or was unavailable.

A documentation edit alone does not close a runtime defect. A test passing does not automatically close an unrelated design or policy conflict.

## 8. Review and remediation cycle

1. Build Chat freezes a reviewable PR/milestone and supplies exact Base SHA and Head SHA.
2. Audit Chat performs a read-only initial review against the current approved ADR/spec and actual diff.
3. Audit Chat records a dated report under `docs/audit/`, using a new file; do not overwrite prior reports.
4. Project Owner decides any strategy, parameter, policy, or risk-acceptance question.
5. Build Chat evaluates each finding, explains any technical disagreement, and implements only accepted changes.
6. Build Chat runs relevant tests/CI and publishes a new exact HEAD.
7. Audit Chat re-reviews the new SHA and changes dispositions only when evidence supports it.
8. Project Owner reviews the final report, verifies required gates, and decides acceptance/merge/release.

For multi-finding work, address blocking/high-risk findings first, then medium/low findings. Do not batch unrelated strategy changes into a remediation commit.

## 9. Evidence boundaries and acceptance

Keep these evidence types separate:
- Repository static review and source inspection.
- Python/unit/regression tests.
- GitHub CI checks.
- MetaEditor compile.
- MT5 runtime/parity.
- MT5 Strategy Tester.
- Forward/demo operation.
- Project Owner acceptance.

CI success is not proof of MetaEditor compilation, runtime correctness, profitability, or live readiness. When MT5 evidence is not available, mark it **NOT TESTED** or **NOT VERIFIED**.

A PR may be recommended for Owner acceptance when:
- Its scope and exact HEAD are confirmed.
- No Critical/High finding remains OPEN.
- Medium/Low findings are fixed, verified, or explicitly dispositioned by the Owner.
- Required exact-HEAD CI/tests pass.
- Required MT5 gates are satisfied for the scope, or explicitly remain a later gate where the PR is documentation-only.
- No strategy decision is inferred or silently changed.
- The Owner explicitly accepts the result.

This internal technical assessment does not override GitHub branch protection, required status checks, or configured review rules. Do not bypass repository protections. If the platform requires a formal approval identity that Audit Chat cannot provide, report that limitation for the Owner to resolve through repository governance.

## 10. Audit history and naming

- Keep all existing audit reports, including third-party/Claude reports, unchanged.
- New ChatGPT reviews must be stored as new dated files, for example:
  `docs/audit/chat-technical-review-pr-8-2026-12-24-<head-sha12>.md`.
- Re-audits use a new file or a clearly separate dated addendum; never rewrite the prior report.
- Every report must name the full exact SHA, review scope, evidence types, limitations, findings, dispositions, and verdict.
- The continuity checkpoint is a living document and must be updated after material decisions, PR state changes, audit dispositions, exact HEAD changes, or CI results.

## 11. Owner approval record

On **2026-12-24**, the Project Owner approved:
- Two separate ChatGPT conversations: one Build & Development chat and one read-only Technical Audit & Review chat.
- External AI audit is no longer a mandatory acceptance dependency for this workflow.
- Audit Chat's role is an internal technical review, not a claim of third-party independence.
- The Project Owner retains all strategy, risk acceptance, project acceptance, merge, and release authority.
- Exact-SHA traceability, append-only audit history, and separation between Build writes and Audit read-only review remain mandatory.

This approval changes governance/workflow only. It does not modify strategy rules, parameter values, hash/CSV contracts, or MQL5 runtime behavior.
