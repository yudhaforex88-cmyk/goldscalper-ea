# ADR Governance and Repository Hygiene Register

**Status:** Proposed governance record; no strategy behavior is set here.  
**Source:** L-14, GV-01 through GV-08, ADR-002 §12–13.

## 1. L-14 disposition

[V] The original L-14 finding concerned governance consistency: missing B0 amendment-history traceability, ADR status remaining Proposed while parts of the design were described as frozen, and branch/commit conventions in CONTRIBUTING conflicting with the per-batch ADR workflow.

Disposition:
- ADR-002 §12 retains the original source-history row and adds dated rows for documentation-only amendments and later approved normative amendments. Proposed draft documents are not recorded as incorporated.
- ADR-002 remains Proposed until all required owner decisions and approval gates are complete. “Frozen” means a scoped decision has been preserved in a proposal; it does not mean the overall ADR has been approved.
- The design specification status is scoped to the document structure only; it does not approve strategy formulas, thresholds or amendments.
- CONTRIBUTING is aligned to repository branches and one issue per batch; branch/commit examples must not contradict the actual branch naming convention.
- PR #3 must not auto-close Issue #2 before B0 acceptance gates are independently verified.

## 2. Evidence status and audit labels — GV-02

Required label meanings:
- [V] Verified statement directly supported by current ADR/source or reproducible repository evidence.
- [I] Inference from verified facts, with assumptions stated.
- [U] Proposal or recommendation; not a strategy decision.

New amendments and subordinate documents must label source rules [V], derived risks [I], and proposed changes [U]. A general “evidence boundary” paragraph does not replace labels on the specific claims/proposals.

## 3. Approval status vocabulary — GV-03

Use one status vocabulary across the document set:
- DRAFT: incomplete proposal; not ready for owner approval.
- PROPOSED: complete proposal awaiting owner decision.
- APPROVED: exact scope/content approved by the named owner and date.
- INCORPORATED: normative text placed in ADR-002 with history reference.
- SUPERSEDED: replaced by a later approved document.

The ADR design document's approval is limited to document structure/workflow; it does not itself approve strategy decisions. A01 and the remaining scope of A02 stay DRAFT until their required decisions are complete; only G-14 from A02 is approved/incorporated. G-22 identity and numeric canonicalization in A05/A07 are approved/incorporated in ADR-002 §8.4. A03, A04, and A06 remain DRAFT/PROPOSED for scope not yet approved and incorporated.

## 4. Legacy summary documents — GV-06

The following are summaries/subordinate records, not independent sources of truth:
- docs/architecture.md
- docs/state-machine.md
- docs/csv-schema.md
- docs/parameters.md
- docs/roadmap.md
- docs/param-hash.md

Each carries a banner stating that ADR-002 controls and proposed A01–A06 changes have no effect until approved and incorporated. After incorporation, summaries must be updated in the same documentation change. A stale summary must not be used as a competing implementation instruction.

## 5. Repository archive and duplicate-directory inventory — GV-07

[V] Independent audit reports:
- root archive goldscalper-ea.zip: 119,154 bytes, 283 entries, includes nested .git data and a 0.1.0-skeleton snapshot; reported SHA-256 prefix 9a4e9062b65a3b00;
- a duplicate nested project path goldscalper-ea/goldscalper-ea/ was reported;
- archive content differs from the current work tree in README, VERSION, CI, docs and .gitignore.

Disposition:
- Preserve the archive and duplicate tree until a complete inventory determines whether they contain unique source/configuration/history.
- Record full SHA-256, archive listing, file-level diff and unique-content disposition before deletion or relocation.
- No deletion is authorized by this register. Owner approval is required for destructive cleanup.
- A future cleanup PR must preserve recoverability and record the resulting repository tree.

## 6. PR and issue linkage — GV-08

PR #3 must describe Issue #2 as related, not as closed, until B0 compile, parity, lint, CI and repository-hygiene gates have independent evidence. Do not use a closing keyword while the PR remains incomplete.

## 7. Batch governance

One issue and one branch per batch. Documentation branches and implementation branches must use the conventions in CONTRIBUTING. Any strategy rule, schema meaning or hash identity change requires an amendment to ADR-002 before the related code is changed. A new audit report must be recorded with the exact audited commit SHA.


## 8. Relationship to the active document-control policy

This file remains the historical governance/repository-hygiene register for L-14 and GV-01..GV-08. It is not a second document-ownership policy or a live project-status dashboard.

The active source-of-truth map, document owner assignments, responsibility boundaries, and same-PR synchronization procedure are maintained in [Document Control and Source of Truth](document-control-and-source-of-truth.md). Operational roles and workflow are maintained in [Project Roles and Workflow](project-roles-and-workflow.md); contributor-facing PR requirements are in [CONTRIBUTING](../../CONTRIBUTING.md).

When this dated register and the active document-control policy differ on process, follow the active policy. When any summary differs from ADR-002 on strategy/architecture, ADR-002 governs. This register remains preserved as an audit/governance history record and must not be treated as a live status register.

## 9. Review governance supersession — GOV-01 Revised (2026-12-26)

The Project Owner approved [Owner-Led Review Policy](owner-led-review-policy.md). This supersedes any prior non-author human approval requirement as a universal PR gate. The project has no external review team; technical quality is maintained through exact-SHA ChatGPT audit, applicable CI, scope verification, documented findings, Owner acceptance, and explicit merge authorization.

Historical records and audit reports remain immutable. This section changes only the current review/acceptance workflow; it does not change strategy rules, technical specifications, or the evidence required for MetaEditor/MT5/Strategy Tester validation. ChatGPT audit must not be represented as a GitHub human approval. GitHub branch protection settings must be inspected separately and must not be described as updated unless verified.
