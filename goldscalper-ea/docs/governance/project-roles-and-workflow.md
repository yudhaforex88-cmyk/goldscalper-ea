# Project Roles, Responsibilities & Workflow

**Project:** GoldScalper EA  
**Status:** OWNER-APPROVED — 2026-12-22; operational responsibility assignment. No strategy behavior is approved or changed here.
**Controlling policy:** [Document Control and Source of Truth](document-control-and-source-of-truth.md)

## 1. Purpose

This document assigns who prepares, implements, validates, audits, approves, and releases project changes. The Project Owner retains final decision authority. ChatGPT Audit Chat performs a separate exact-SHA technical audit but does not own project direction or formal GitHub approval. The Architecture and Documentation Coordinator keeps specifications and summaries aligned but cannot approve their own strategy proposals.

## 2. Roles

### 2.1 Project Owner / Strategy Owner

**Accountable for project direction, strategy decisions, acceptance, and release.**

Responsibilities:
- Set project objectives, priorities, scope, batch boundaries, and release criteria.
- Approve or reject strategy rules, formulas, parameter defaults/ranges/steps, hash/schema semantics, and changes to locked decisions.
- Resolve decisions marked `OPEN` in the strategy decision register.
- Approve normative ADR amendments before dependent implementation begins.
- Approve coding/remediation plans where the project governance requires Owner approval.
- Review audit findings and decide owner-controlled dispositions.
- Perform or explicitly delegate MetaEditor/MT5 validation; approve the resulting evidence for project acceptance.
- Decide whether gates are closed and authorize merge, tag, or release.

Authority limits:
- No acceptance claim is inferred from GitHub `mergeable`, CI success, or an auditor recommendation alone.
- A decision is recorded only for the exact wording and date the Owner approved.

### 2.2 Architecture & Documentation Coordinator

**Responsible for architecture coordination, specification drafting, document ownership map, and synchronization.**

Responsibilities:
- Draft ADRs, amendments, coding specifications, design notes, and acceptance plans.
- Maintain the document-control map, strategy-decision-register, and derived indexes such as `docs/open-items.md`.
- Check source-of-truth consistency before implementation and after audit remediation.
- Review code and audit reports against the approved ADRs and exact source commit.
- Classify feedback as confirmed defect, specification mismatch, Owner decision, missing evidence, or out-of-scope proposal.
- Prepare a change-impact list identifying all documents and tests that must move together.
- Keep README/summary documents linked to authoritative sources rather than maintaining duplicate normative tables.

Authority limits:
- Cannot approve strategy rules, numeric values, parameter changes, schema meaning, or locked architecture decisions.
- Cannot change `OPEN` to `APPROVED` without explicit Owner evidence.
- Cannot mark a decision `INCORPORATED` before its text and history entry exist in ADR-002.
- Cannot present a drafted audit disposition as an independent review.

### 2.3 Implementation Author / Engineering Contributor

**Responsible for source changes and implementation-facing documentation for an approved scope.**

Responsibilities:
- Implement only from an approved ADR, accepted finding, or explicit Owner direction and an applicable coding plan.
- Update source, tests, implementation docs, schemas, and changelog items directly affected by the change.
- Keep implementation behavior aligned with the normative documents; stop and raise a conflict instead of inventing an `OPEN` policy.
- Provide exact base/head SHA, changed-file list, test commands/results, and evidence references.
- Respond to audit findings with a reproducible technical explanation and a bounded fix.

Authority limits:
- Cannot expand strategy scope or silently alter defaults, ranges, steps, formulas, schema meanings, or locked decisions.
- Must not claim that its own implementation has passed the separate ChatGPT technical audit.
- Must not claim MT5 validation without actual MT5 evidence.

### 2.4 ChatGPT Audit Chat — Technical Audit

**Responsible for exact-SHA technical conformance audit of a named repository snapshot. This is a separate project control, not a GitHub human review or external certification.**

Responsibilities:
- Record exact repository, branch, base SHA, head SHA, PR, and audit scope.
- Review implementation against approved ADRs, coding contracts, acceptance criteria, and current source.
- Run available static checks/tests and identify which tests could not be run.
- For each finding, report stable ID, severity, exact path/location, evidence, impact, expected behavior, recommendation, and whether Owner approval is needed.
- Distinguish verified facts, inferences, and proposals.
- Record the audit disposition against the exact HEAD that was audited; re-audit when the relevant source changes.

Authority limits:
- Does not own project direction or final strategy approval.
- Must not modify normative ADRs, source behavior, or Owner decision status in the auditor role.
- Must not convert recommendations into implementation instructions without Owner approval where required.
- Must not describe Python/CI checks as MetaEditor compile or MT5 runtime evidence.
- Must not call an intentionally deferred B0 `SKELETON` module a defect unless a written B0 acceptance criterion requires it.

### 2.5 MT5 Validation Operator

**Responsible for direct validation in the actual Windows MetaEditor/MT5 environment.**

Responsibilities:
- Compile the specified EA, indicator, and parity/test scripts using the required MetaEditor build.
- Run specified MT5 parity, Strategy Tester, or runtime scenarios.
- Record terminal/editor build, exact source checkout or SHA-256 for tested files, inputs, commands/settings, logs, errors, warnings, and output.
- Clearly identify tests that were not run or could not be reproduced.

Current assignment: the Project Owner performs this role unless a specific operator is delegated.

### 2.6 Release Maintainer

**Responsible for merge and release mechanics after acceptance gates close.**

Current assignment: Project Owner.

Responsibilities:
- Confirm applicable exact-HEAD CI and technical-audit controls are complete; do not require a non-author human review solely under superseded governance.
- Confirm all mandatory owner decisions are approved/incorporated.
- Confirm no unverified gate is represented as PASS.
- Merge only the intended PR and record release metadata.

A branch being technically mergeable does not mean the PR is approved for merge.

## 3. Responsibility matrix

R = performs the work; A = final accountability/approval; C = consulted; I = informed.

Current allocation: Project Owner saat ini merangkap MT5 Operator dan Release Maintainer. Ketiga fungsi tetap dipisahkan dalam matriks agar delegasi dan bukti pelaksanaannya eksplisit.

| Aktivitas | Project Owner | Coordinator | Implementer | ChatGPT Audit Chat | MT5 Operator | Release Maintainer |
|---|---:|---:|---:|---:|---:|
| Strategy scope and rules | A/R | C | I | C | I | I |
| Approve OPEN strategy decisions | A/R | C | I | C | I | I |
| Draft ADR/amendment and coding plan | A | R | C | C | I | I |
| Maintain document ownership/status indexes | A | R | C | C | I | I |
| Implement source and regression tests | A for scope | C | R | I | I | I |
| Run CI/static/Python tests | A for acceptance | C | R | R when reproducing audit | I | I |
| Run MetaEditor/MT5 validation | A | C | C | C | R | I |
| Technical audit of exact HEAD | A for disposition | C | C/responds | R | C | I |
| Decide finding closure requiring Owner action | A/R | C | C | evidence/verdict | C | I |
| Merge/tag/release | A | C | I | C | I | R |

**Separation rule:** Build Chat authors and implements changes; Audit Chat performs the separate technical audit. Audit Chat is not a GitHub human reviewer and cannot submit a formal APPROVE review. The Project Owner accepts or rejects the audit findings and authorizes merge.

## 4. Development and audit workflow

1. Owner confirms scope, intended outcome, and any decisions required.
2. Coordinator identifies the authoritative documents and creates a change-impact checklist.
3. If a strategy/parameter/schema decision is OPEN, Owner resolves it and the register is updated before dependent implementation.
4. Coordinator prepares or updates the ADR/amendment and coding/acceptance plan.
5. Owner approves normative decisions and required plans.
6. Implementer changes source, tests, and affected implementation documents in a bounded branch/PR.
7. CI and local checks run on the exact proposed HEAD. Failed or unavailable checks remain visible.
8. Owner/MT5 Operator performs Windows MetaEditor/MT5 checks where required and adds a commit-bound evidence file.
9. ChatGPT Audit Chat audits that exact HEAD, not an older branch snapshot or a PR title.
10. Coordinator reconciles findings to the source-of-truth documents and prepares a remediation package; Owner decides any policy/strategy question.
11. Implementer fixes accepted findings; new evidence and re-review refer to the new exact HEAD.
12. Owner confirms gates, then Release Maintainer merges or tags the approved result.

## 5. MetaEditor and MT5 evidence requirements

CI, Python tests, source lint, MetaEditor compilation, MT5 runtime parity, Strategy Tester, and ChatGPT technical audit are separate evidence types.

For each MT5 evidence record, include:
- Repository and exact commit SHA, or SHA-256 for every tested source file when checkout SHA is unavailable.
- MetaEditor and terminal version/build.
- EA/script filename and compile result, error count, warning count.
- Input values or `.set` fixture identity/hash and relevant tester settings.
- Experts/Journal output and parity result when run.
- Explicit limitations and tests not executed.

ChatGPT Audit Chat must mark MetaEditor/MT5 checks `NOT VERIFIED` when valid environment evidence is unavailable.

## 6. Change-control rules

- ADR-002 and explicitly incorporated Owner decisions remain the normative strategy/architecture authority.
- Audit recommendations do not authorize code or policy changes by themselves.
- A `LOCKED` decision cannot be changed unilaterally.
- An `OPEN` decision cannot be filled with an inferred default from code, fixtures, legacy notes, or another auditor's recommendation.
- Updates to source, relevant docs, tests, and changelog belong in the same PR unless the change-impact policy explicitly separates them.
- Audit reports and evidence are append-only. Use a new report/addendum path for later reviews or corrections.
- Repository cleanup and archive deletion/moves require inventory and explicit Owner approval.

## 7. B0 scope boundary

B0 is a foundation stage. An intentionally marked `SKELETON` module is not automatically a defect because its later-stage behavior is absent. Audit it against the B0 acceptance criteria, and report later-batch work as deferred or blocked by its listed prerequisites.

No compile, hash-parity, or documentation pass implies strategy completeness, backtest validity, demo readiness, or live-trading readiness.

## 8. Governing principle

**The Owner decides. The Coordinator keeps the approved design and documents synchronized. Build Chat implements the code. ChatGPT Audit Chat performs the separate exact-SHA technical audit. The MT5 Operator supplies environment-specific evidence. The Project Owner, acting as Release Maintainer, merges only after applicable gates are accepted and explicit authorization is given. A non-author human GitHub approval is not a mandatory universal gate under GOV-01 Revised.**

## 9. Owner approval record

On 2026-12-22, the Project Owner approved this responsibility assignment and workflow, including the separation between implementation and independent audit, the Owner's strategy/acceptance authority, and the requirement for exact-HEAD evidence. This approval is limited to project governance and does not approve or change strategy rules, parameter values, or EA runtime behavior.

## 10. Owner-Led Review governance update — 2026-12-26

The earlier workflow sections describing an Independent Audit Team as a mandatory separate human team and requiring non-author approval are superseded by [Owner-Led Review Policy](owner-led-review-policy.md). The project has one Project Owner and no external review team; non-author human approval is not a routine mandatory merge gate.

The operational separation remains:
- Build Chat performs implementation and repository-wide documentation synchronization.
- Audit Chat performs exact-SHA technical audit and may publish append-only audit-report documentation only. It remains prohibited from changing source, strategy, parameters, ADR/spec/governance decisions, branches, PR state, or merge status.
- ChatGPT Audit Chat must not present itself as a GitHub human reviewer or submit an APPROVE review.
- The Project Owner evaluates findings, accepts residual risks, records final acceptance, and separately authorizes every merge.

The RACI and role labels in earlier sections must be interpreted consistently with this update: ChatGPT technical audit is a project control, not an external human reviewer or formal GitHub approval. Exact-SHA evidence, CI, technical audit, Owner acceptance, and explicit merge authorization remain mandatory.


## 11. Owner-approved local-first workflow — 2026-12-28

This operational overlay takes precedence over earlier broad workflow sequencing where they conflict. It does not change ADR-002, approved strategy decisions, parameter contracts, CSV schema, or the Owner-Led Review policy.

### 11.1 Current development objective

The initial objective is to make GoldScalper EA testable using the resources already available on the Project Owner's Windows PC:

- MetaEditor and the local MT5 terminal/Strategy Tester.
- The existing repository, Git workflow, and local Python environment.
- Existing CSV telemetry and schema contracts.
- Local offline analysis and candidate `.set` generation from CSV.

A dedicated server, Debian/OCI environment, external timezone-data build infrastructure, or production Trusted UTC service is not a prerequisite for this initial stage. Related timezone/trust work is **DEFERRED**, not cancelled or rejected. Its approved policy decisions remain binding and must not be silently replaced.

### 11.2 Mandatory chat approval before every change

Every bounded repository change package requires explicit Project Owner approval in chat **before implementation**, including:
- source-code changes and bug fixes;
- refactoring and dependency/build changes;
- parameter, preset, hash, or CSV changes;
- tests, scripts, and test fixtures;
- specifications, governance, README, and other documentation.

Before asking for approval, Build Chat must provide a concise proposal containing:
1. problem and intended outcome;
2. exact scope and files/components expected to change;
3. technical approach and alternatives where material;
4. strategy, risk, compatibility, and data implications;
5. tests/evidence planned and known limitations;
6. explicit items that will not be changed.

Approval is limited to that proposal and scope. Silence, ambiguous acknowledgements, prior approval of a different task, or approval of a document alone must not be treated as authorization for implementation. If new findings require scope expansion or a materially different approach, stop and request approval again.

No automatic implementation, merge, release, or deployment follows from an approval. Merge and release each require their own explicit Owner authorization.

### 11.3 Lean implementation and test sequence

1. **Baseline inspection:** verify exact branch/commit, source state, current parameter inventory, CSV schema/writer, available tests, and local MT5 integration.
2. **Minimum runnable EA:** propose and implement only the bounded work needed to compile and run the currently approved behavior in local MT5. Do not invent missing strategy rules to make the EA trade.
3. **Local Strategy Tester smoke test:** verify initialization, test execution, logs, and output files. A smoke test is not evidence of strategy completeness or profitability.
4. **CSV integrity:** validate actual emitted CSV against the existing approved schema and parameter identity. Do not create a new schema or add fields without Owner approval.
5. **Offline CSV analysis:** use local Python to inspect and compare runs. Generate candidate `.set` files only from the existing authorized parameter space and approved canonicalization.
6. **Candidate retest:** run each selected candidate in MT5 Strategy Tester and retain run identity, input file/hash, tester settings, data interval, and results.
7. **Stronger validation:** walk-forward, untouched holdout, stress, and forward/demo work remain governed by ADR-002 and the applicable evaluation decisions. Exploratory CSV analysis is not final candidate acceptance.

The immediate next deliverable is a verified baseline and a proposed minimum runnable/testable implementation plan—not an assumption that all strategy modules are already complete.

### 11.4 Infrastructure deferral and non-bypass rule

The following workstreams are deferred from the initial local-first objective unless the Owner separately reprioritizes them:
- Debian archive trust bootstrap and fingerprint acceptance;
- OCI image/package acquisition and controlled toolchain provisioning;
- timezone dataset generator, TZif build pipeline, and production package loader;
- production Trusted UTC provider/transport and monotonic-clock implementation;
- deployment/server automation.

Deferral does not revoke DG-O01 through DG-O26B, the approved B1 decisions, or any other existing policy. It also does not authorize using broker server time, fixed-hour substitutions, hard-coded schedules, or unvalidated timezone assumptions where an approved rule requires validated UTC/timezone evidence. If a required strategy/test path is blocked by a deferred dependency, report the exact blocker and request a bounded Owner decision.

### 11.5 Status reporting

Every status update must separately report:
- **Engineering Foundation Status** — compile/integration/CSV/tooling evidence, each tied to exact SHA and environment.
- **Trading Strategy Implementation Status** — approved rules, implemented behavior, tests, remaining skeletons, and unresolved Owner decisions.

Never equate compile success, a Strategy Tester launch, CSV generation, or parameter optimization with strategy completeness, statistical validity, profitability, or live readiness.
