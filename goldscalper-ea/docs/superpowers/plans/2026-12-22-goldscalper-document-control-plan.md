# GoldScalper Document Control Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [x]`) syntax for tracking.

**Goal:** Establish a single document-control policy, explicit role ownership, synchronized repository documentation, and CI safeguards against stale links, duplicate normative sections, and overwritten audit evidence.

**Architecture:** Keep the existing repository layout. Add one authoritative governance document and use existing role/workflow and CONTRIBUTING files as the operational entry points. Add a lightweight standard-library Python documentation linter to the existing CI job; preserve audit history as immutable snapshots and add new reports/addenda under new paths.

**Tech Stack:** Markdown, Python 3.13 standard library, pytest, GitHub Actions.

**Spec:** `docs/superpowers/specs/2026-12-22-goldscalper-document-control-design.md`

## Global Constraints

- ADR-002 remains the only normative source for approved strategy and architecture behavior.
- An auditor's recommendation is not a strategy-owner decision.
- The Owner remains final decision-maker and merge/release authority.
- No strategy defaults, parameter values, optimizer ranges/steps, or trade behavior may change.
- Existing audit reports/evidence are immutable records; corrections use separate addenda.
- MQL5 compile and MT5 runtime evidence cannot be inferred from Python tests or GitHub CI.

## Review Focus

- Relative links inside nested docs may resolve against the wrong directory; resolve them from the Markdown file's parent.
- Markdown fenced examples can contain path-like strings; the linter must not interpret fenced code as links.
- Repeated unnumbered headings can be legitimate; only duplicate numbered section identifiers are errors.
- Historical audit files can only be restored to a documented exact prior blob; future modifications/deletions must fail CI.
- Pull requests targeting non-main working branches must still run the same validation workflow.

---

### Task 1: Establish governance source-of-truth and responsibility policy

**Files:**
- Create: `docs/governance/document-control-and-source-of-truth.md`
- Modify: `docs/governance/project-roles-and-workflow.md`
- Modify: `docs/governance/adr-governance-and-repository-hygiene.md`
- Modify: `CONTRIBUTING.md`
- Modify: `README.md`

**Interfaces:**
- Consumes: current ADR hierarchy, strategy decision register, parameter inventory, coding ADRs, CSV schema docs, audit/evidence layout.
- Produces: authoritative document ownership matrix, RACI responsibility matrix, update-impact matrix, PR documentation checklist.

- [x] Write the control document with one authority path per domain, document maintainer/approver, lifecycle statuses, immutable-record rule, and update matrix.
- [x] Update role/workflow to define Owner, Coordinator, Implementer, Independent Auditor, MT5 Operator, and Release Maintainer without granting strategy authority to non-Owner roles.
- [x] Update CONTRIBUTING with the mandatory same-PR synchronization checklist and exact-SHA evidence requirements.
- [x] Update README with links to governance entry points and concise source-of-truth navigation.
- [x] Ensure the ADR/repository hygiene register points to the new policy and does not repeat it as a second policy.
- [x] Check changed documents for consistent status vocabulary and authority wording.

### Task 2: Restore immutable audit history and isolate the remediation addendum

**Files:**
- Restore: `docs/audit/independent-audit-report-2026-12-22-g22.md` from base commit `0a106600fda8db9b732e8791bcb1e273c1105f796b5267f8a2902cb8f09d1485`
- Restore: `docs/audit/evidence/MT5-G22-COMPILE-PARITY-2026-12-22.md` from the same base commit
- Create: `docs/audit/remediation-addendum-pr5-g22-2026-12-22.md`

**Interfaces:**
- Consumes: immutable Owner-supplied audit/evidence snapshot at the PR #6 base.
- Produces: preserved original audit/evidence plus a separate remediation disposition file tied to PR #6 HEAD.

- [x] Restore the original audit report and evidence exactly; do not summarize or rewrite them.
- [x] Create a separate remediation addendum with F-01 through F-09 dispositions and exact branch/commit boundaries.
- [x] Correct F-01 count to six optimized double inputs, grounded in `Inputs.mqh` and the 11-field contract; do not invent a seventh input.
- [x] Label unapproved precision wording as proposed and keep it out of normative ADR-002 until Owner approval.
- [x] Update the PR body or README only where needed to point to the new addendum; do not present historical evidence as validation for remediation HEAD.

### Task 3: Add preventive documentation CI checks

**Files:**
- Create: `scripts/lint_docs.py`
- Create: `tests/python/test_lint_docs.py`
- Create: `docs/audit/immutable-history-allowlist.json`
- Modify: `../.github/workflows/ci.yml` (repository-root workflow path: `.github/workflows/ci.yml`)

**Interfaces:**
- Consumes: Markdown links, numbered headings, Git diff against PR base, exact historical blob IDs.
- Produces: nonzero CI result for broken local links, duplicate numbered sections, or modified/deleted historical audit/evidence records.

- [x] Implement link parsing that skips fenced code blocks, external URLs, and anchor-only references.
- [x] Validate repository-relative file/directory targets from each Markdown file's parent path.
- [x] Reject duplicate numbered heading identifiers within one Markdown file while allowing repeated ordinary headings.
- [x] Compare PR changes against the base ref; block modified/deleted audit snapshots/evidence except for the two exact, hash-pinned restorations in this package.
- [x] Pin restoration exceptions to exact Git blob SHAs; any later content change must fail.
- [x] Add pytest coverage for valid/broken nested links, fenced-code exclusion, duplicate/unique numbered headings, new-vs-modified audit files, and exact-hash restoration allowlist.
- [x] Change pull_request trigger to run for all target branches and ensure full base history is available for the audit-history diff check.
- [x] Add documentation lint step to CI.

### Task 4: Final synchronization and verification

**Files:**
- Inspect all files changed in Tasks 1–3.
- Update any broken link or stale ownership/status reference discovered.

- [x] Verify all source-of-truth paths in the new matrix exist on the branch.
- [x] Verify no duplicate §8.4 section remains in ADR-002; restore the base normative file if the PR #6 addendum appended an unincorporated second §8.4.
- [x] Restore the Owner-approved A07 text from the base if PR #6 replaced it with an unapproved shortened rewrite; keep the 2026-12-22 clarification as a proposal in the separate addendum.
- [x] Run documentation lint, include lint, and `python -m pytest -q` through exact-HEAD GitHub Actions; final run #287 passed with 71 tests.
- [x] Configure pull_request for every target branch and verify the docs-branch push workflow fetched `fix/g22-independent-review-remediation` and passed the exact three-dot history check; PR-event activation takes effect once this workflow is present on the base branch.
- [x] Re-fetch PR metadata and exact changed-file list; PR #5 and PR #6 remain unmerged and Draft.
- [x] Create PR #7 as Draft targeting `fix/g22-independent-review-remediation`; do not merge either PR.

## Final acceptance

- One current document authority map and one role assignment policy.
- No audit/evidence history loss.
- No duplicate normative ADR section.
- CI enforces documentation integrity and runs for non-main PR targets.
- No strategy or MQL5 runtime behavior changed.
- Draft PR remains separate from the implementation PR until Owner review.
