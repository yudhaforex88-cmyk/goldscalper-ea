# Project Roles, Responsibilities & Workflow

**Project:** GoldScalper EA  
**Status:** OWNER-APPROVED — 2026-12-24; two-chat Build–Audit operating model. Governance only; no strategy behavior is approved or changed here.  
**Controlling policies:** [Document Control and Source of Truth](document-control-and-source-of-truth.md) and [Build–Audit Chat Operating Model](build-audit-chat-operating-model.md).

## 1. Purpose

This document defines who decides, builds, reviews, validates, accepts, and releases project changes. The Project Owner retains final authority. Build Chat implements approved scope. Audit Chat performs a read-only internal technical review of exact repository snapshots. The two-chat separation is a process boundary, not an external third-party audit.

## 2. Roles

### 2.1 Project Owner / Strategy Owner

**Accountable for project direction, strategy decisions, risk acceptance, project acceptance, and release.**

Responsibilities:
- Set project objectives, priorities, scope, batch boundaries, and release criteria.
- Approve or reject strategy rules, formulas, parameter defaults/ranges/steps, hash/schema semantics, and changes to locked decisions.
- Resolve decisions marked `OPEN` in the strategy decision register.
- Approve normative ADR amendments before dependent implementation begins.
- Decide finding dispositions that affect strategy, risk, or accepted project risk.
- Perform or explicitly delegate MetaEditor/MT5 validation and approve its evidence.
- Decide whether gates are closed and authorize merge, tag, or release.

Authority limits:
- No acceptance claim is inferred from GitHub `mergeable`, CI success, or an Audit Chat recommendation alone.
- A decision is recorded only for the exact wording and date the Owner approved.
- The Owner may request an external audit, but it is not a mandatory dependency under the two-chat workflow unless required by repository policy or explicitly reintroduced.

### 2.2 Build Chat — Architecture & Implementation Coordinator

**Responsible for architecture, documentation, implementation planning, source/test changes, and remediation.**

Responsibilities:
- Draft ADRs, amendments, specifications, coding plans, design notes, acceptance plans, and continuity updates.
- Maintain the document-control map, strategy-decision register, and derived indexes.
- Implement only approved ADR/specification scope and explicit Owner instructions.
- Update source, tests, implementation docs, schemas, and changelog items directly affected by an approved change.
- Keep exact Base SHA, Head SHA, changed-file list, test commands/results, and evidence references.
- Prepare complete Audit Chat handoffs and answer technical questions about implementation.
- Reconcile and remediate findings that are verified or accepted for action.
- Keep README and summary documents linked to authoritative sources rather than maintaining duplicate normative rules.

Authority limits:
- Cannot approve strategy rules, numeric values, parameter changes, schema meaning, or locked architecture decisions.
- Cannot change `OPEN` to `APPROVED` without explicit Owner evidence.
- Cannot mark a decision `INCORPORATED` before its text and history entry exist in ADR-002.
- Cannot self-certify its own changes as Audit Chat review.
- Cannot claim MetaEditor/MT5 validation without actual environment evidence.

### 2.3 Audit Chat — Technical Reviewer

**Responsible for read-only internal technical review of a named repository snapshot.**

Responsibilities:
- Confirm exact repository, PR, base SHA, head SHA, branch, and audit scope from GitHub.
- Independently inspect the diff, relevant ADR/specification, source files, tests, CI, and available MT5 evidence.
- Check architecture, MQL5 lifecycle, broker/account/symbol behavior, execution, protective management, error handling, regression coverage, and evidence boundaries as relevant to scope.
- Produce stable Finding IDs with severity, classification, exact evidence, impact, expected behavior, recommendation, Owner-decision requirement, and acceptance test.
- Re-review remediation only against the new exact Head SHA.
- State all unavailable or unexecuted checks as `NOT TESTED` / `NOT VERIFIED`.

Restrictions:
- Read-only: no repository file changes, blob/tree/commit creation, branch/PR mutation, review submission, review approval, thread resolution, merge, tag, or release.
- Does not modify ADRs, strategy decisions, parameter baselines, tests, or source.
- Does not make strategy or risk decisions for the Owner.
- Must not call itself an external, independent, or third-party auditor.
- Cannot grant project acceptance or satisfy a formal GitHub reviewer identity requirement.

### 2.4 MT5 Validation Operator

**Responsible for direct validation in the actual Windows MetaEditor/MT5 environment.**

Responsibilities:
- Compile the specified EA, indicator, and parity/test scripts using the required MetaEditor build.
- Run specified MT5 parity, Strategy Tester, or runtime scenarios.
- Record terminal/editor build, exact source checkout or SHA-256 for tested files, inputs, commands/settings, logs, errors, warnings, and output.
- Clearly identify tests that were not run or could not be reproduced.

Current assignment: the Project Owner performs this role unless a specific operator is delegated.

### 2.5 Release Maintainer

**Responsible for merge and release mechanics after acceptance gates close.**

Current assignment: Project Owner.

Responsibilities:
- Confirm Audit Chat technical assessment and Owner dispositions are recorded.
- Confirm required CI, branch protection, and GitHub review requirements are satisfied.
- Confirm all mandatory Owner decisions are approved/incorporated.
- Confirm no unverified gate is represented as PASS.
- Merge only the intended PR and record release metadata.

A branch being technically mergeable does not mean the PR is accepted for merge.

## 3. Responsibility matrix

R = performs the work; A = final accountability/approval; C = consulted; I = informed.

Current allocation: Project Owner currently also acts as MT5 Operator and Release Maintainer. The functions remain separate in the matrix so future delegation and evidence are explicit.

| Activity | Project Owner | Build Chat | Audit Chat | MT5 Operator | Release Maintainer |
|---|---:|---:|---:|---:|---:|
| Strategy scope and rules | A/R | C | C | I | I |
| Approve OPEN strategy decisions | A/R | C | C | I | I |
| Draft ADR/amendment and coding plan | A | R | C | I | I |
| Maintain document ownership/status indexes | A | R | C | I | I |
| Implement source and regression tests | A for scope | R | I | I | I |
| Run CI/static/Python tests | A for acceptance | R | R when reproducing within available tools | I | I |
| Run MetaEditor/MT5 validation | A | C | C | R | I |
| Internal technical review of exact HEAD | A for disposition | C/responds | R | C | I |
| Decide finding closure requiring Owner action | A/R | C | evidence/recommendation | C | I |
| Merge/tag/release | A | C | C | I | R |

**Separation rule:** Build Chat authors/remediates; Audit Chat reviews read-only in a separate conversation. Audit Chat's report is an internal technical review, not an external independent audit. Build Chat may disagree with a finding, but must provide source/test evidence and leave final Owner-controlled decisions to the Owner.

## 4. Development and review workflow

1. Owner confirms scope, intended outcome, and any decisions required.
2. Build Chat identifies authoritative documents and creates a change-impact checklist.
3. If a strategy/parameter/schema decision is OPEN, Owner resolves it and the register is updated before dependent implementation.
4. Build Chat prepares or updates ADR/amendment and coding/acceptance plan.
5. Owner approves normative decisions and required plans.
6. Build Chat changes source, tests, and affected implementation documents in a bounded branch/PR.
7. CI and local checks run on the exact proposed HEAD. Failed or unavailable checks remain visible.
8. Owner/MT5 Operator performs Windows MetaEditor/MT5 checks where required and adds a commit-bound evidence file.
9. Audit Chat reviews the exact HEAD read-only, using the approved ADR/specification and actual diff.
10. Build Chat reconciles findings; the Owner decides policy/strategy/risk questions.
11. Build Chat fixes accepted findings, runs relevant regression checks, and publishes a new exact HEAD. Audit Chat re-reviews that new SHA.
12. Owner confirms gates and authorizes Release Maintainer to merge or tag the approved result.

## 5. MetaEditor and MT5 evidence requirements

CI, Python tests, source lint, MetaEditor compilation, MT5 runtime parity, Strategy Tester, and Audit Chat review are separate evidence types.

For each MT5 evidence record, include:
- Repository and exact commit SHA, or SHA-256 for every tested source file when checkout SHA is unavailable.
- MetaEditor and terminal version/build.
- EA/script filename and compile result, error count, warning count.
- Input values or `.set` fixture identity/hash and relevant tester settings.
- Experts/Journal output and parity result when run.
- Explicit limitations and tests not executed.

Audit Chat must mark MetaEditor/MT5 checks `NOT VERIFIED` when valid environment evidence is unavailable.

## 6. Change-control rules

- ADR-002 and explicitly incorporated Owner decisions remain the normative strategy/architecture authority.
- Audit Chat recommendations do not authorize code or policy changes by themselves.
- A `LOCKED` decision cannot be changed unilaterally.
- An `OPEN` decision cannot be filled with an inferred default from code, fixtures, legacy notes, or an Audit Chat recommendation.
- Updates to source, relevant docs, tests, and changelog belong in the same PR unless the change-impact policy explicitly separates them.
- Audit reports and evidence are append-only. Use a new report/addendum path for later reviews or corrections.
- Repository cleanup and archive deletion/moves require inventory and explicit Owner approval.
- Existing external audit reports remain immutable historical records; new two-chat reviews use the label and naming convention in the Build–Audit Chat Operating Model.

## 7. B0 scope boundary

B0 is a foundation stage. An intentionally marked `SKELETON` module is not automatically a defect because its later-stage behavior is absent. Review it against the B0 acceptance criteria, and report later-batch work as deferred or blocked by its listed prerequisites.

No compile, hash-parity, CI, or documentation pass implies strategy completeness, backtest validity, demo readiness, or live-trading readiness.

## 8. Governing principle

**The Owner decides. Build Chat designs and implements approved work. Audit Chat reviews the exact repository snapshot read-only. The MT5 Operator supplies environment-specific evidence. The Release Maintainer merges only after Owner acceptance and all applicable repository gates are satisfied.**

## 9. Owner approval record

On 2026-12-22, the Project Owner approved the original responsibility assignment and exact-HEAD evidence requirements.

On **2026-12-24**, the Project Owner replaced the mandatory external-AI-audit workflow with the two-chat operating model: a dedicated Build & Development conversation and a separate read-only Technical Audit & Review conversation. This changes governance and review workflow only; it does not approve or change strategy rules, parameter values, hash/CSV contracts, or EA runtime behavior.
