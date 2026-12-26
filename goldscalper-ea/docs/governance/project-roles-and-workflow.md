# Project Governance – Roles, Responsibilities & Workflow

**Project:** GoldScalper EA  
**Scope:** B0 Foundation and subsequent approved development stages

## 1. Purpose

This document defines responsibilities, decision authority, and the development–audit workflow for GoldScalper EA.

The purpose of independent audit is to verify that implementation conforms to the project's approved direction, architecture, ADRs, and scope. Audit findings must not independently change the project's direction or trading strategy.

## 2. Roles and Responsibilities

### 2.1 Project Owner

The Project Owner is the final decision-maker.

Responsibilities:
- Set and maintain the project's objectives, priorities, and development scope.
- Approve or reject ADRs, architecture decisions, and changes to trading rules.
- Resolve decisions marked `OPEN`.
- Approve coding plans before implementation when approval is required.
- Perform compilation and direct MT5 validation through MetaEditor.
- Provide compile logs, warnings, errors, and test evidence to the development and audit workflow.
- Approve changes that affect locked decisions, strategy parameters, or normative project documents.

### 2.2 ChatGPT – Architecture and Coding Coordinator

Responsibilities:
- Draft and maintain ADRs and technical specifications.
- Prepare coding and remediation plans based on approved decisions.
- Check proposed changes for consistency with locked decisions and the current project architecture.
- Review independent audit reports and assess findings against the actual code and approved specifications.
- Classify findings as confirmed defects, specification nonconformities, open owner decisions, unverified evidence, or out-of-scope work.
- Prepare actionable remediation plans with scope and acceptance criteria.

Authority limits:
- Must not change trading rules, strategy parameters, or locked architecture decisions without Project Owner approval.
- Must not treat an auditor recommendation as an approved implementation decision.
- Must not claim MT5 compilation or runtime success without evidence from the relevant MT5 environment.

### 2.3 Independent Audit Team

Responsibilities:
- Audit the specified repository baseline and commit.
- Check implementation against approved ADRs, README documentation, specifications, and locked decisions.
- Run applicable static checks and tests within the available audit environment.
- Report defects, risks, nonconformities, and missing evidence.
- For each finding, provide the affected file and code location, severity, impact, reproducible evidence, and recommendation.
- Clearly distinguish confirmed findings from hypotheses and items that could not be verified.

Authority limits:
- Does not own project direction or final architecture decisions.
- Must not introduce or impose new trading rules or parameter values.
- Must not modify locked ADR decisions or strategy behavior by recommendation alone.
- Must not classify intentionally deferred or out-of-scope `SKELETON` modules as B0 failures without a documented scope requirement.
- Must not report a test as passed when it was not executed or when supporting evidence is unavailable.

### 2.4 Coding and Implementation

Implementation is performed only against an approved coding plan and the applicable ADRs.

Requirements:
- Each change must have a defined scope and acceptance criteria.
- Code changes must not silently introduce new strategy decisions.
- Changes must be traceable to an approved ADR, an accepted audit finding, or an explicit Project Owner decision.
- The resulting commit and changed-file list must be made available for independent review.

## 3. Development and Audit Workflow

1. The Project Owner confirms the objective, scope, and relevant decisions.
2. ChatGPT prepares or updates the ADR and coding plan.
3. The Project Owner approves decisions and plans that require approval.
4. Implementation is performed against the approved plan.
5. The implementation baseline is submitted to the Independent Audit Team.
6. The audit team reports findings with evidence and verification status.
7. ChatGPT evaluates findings against the approved project baseline and prepares a remediation plan.
8. The Project Owner decides any unresolved or owner-controlled questions.
9. Approved remediation is implemented and submitted for re-audit where appropriate.
10. The Project Owner performs the required MetaEditor/MT5 validation.
11. Project status is updated only from available implementation and test evidence.

## 4. MetaEditor and MT5 Validation

Direct compilation through MetaEditor MT5 is the responsibility of the Project Owner.

The relevant source files include, according to the current test scope:
- `GoldScalper.mq5`
- `ParamHashParity.mq5`

The Project Owner records and shares the applicable evidence:
- Compile result.
- Error and warning counts.
- MetaTrader 5 / MetaEditor build or version.
- Parity-test result, when executed.
- Relevant logs or screenshots.

The Independent Audit Team may perform source inspection, static checks, and tests available in its environment. It must mark MetaEditor compilation and MT5 runtime tests as `NOT VERIFIED` unless it has valid evidence from those environments. A local static check or Python test is not a substitute for an MT5 compile or runtime test.

## 5. Change Control and Decision States

- Approved ADRs and explicitly locked decisions are normative.
- A `LOCKED` decision must not be changed unilaterally.
- An `OPEN` decision must be referred to the Project Owner; implementers and auditors must not invent a value or policy to fill the gap.
- An audit recommendation is not, by itself, authorization to change code or project policy.
- Changes requiring approval must have an explicit decision and an associated coding plan before implementation.
- Repository cleanup actions such as deleting, moving, or restructuring tracked files require inspection and Project Owner approval when they may affect project history, build paths, or deliverables.

## 6. B0 Scope and Project Direction

B0 remains the foundation stage as defined by the approved project documents. A module intentionally marked `SKELETON` is not automatically a defect merely because its full behavior is not yet implemented. The audit must assess it against the agreed B0 scope and record deferred implementation separately.

Audit findings may identify a genuine mismatch with an approved requirement. They do not authorize expansion or redirection of the project scope.

## 7. Governing Principle

**The Independent Audit Team verifies conformance. ChatGPT coordinates architecture, specifications, and coding plans. The Project Owner retains final decision authority and performs direct MetaEditor MT5 validation.**

All parties work to keep GoldScalper EA consistent with its approved direction. No party may unilaterally change that direction, the locked strategy rules, or the normative architecture.
