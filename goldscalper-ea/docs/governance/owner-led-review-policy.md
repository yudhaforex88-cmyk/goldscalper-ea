# Owner-Led Review Policy — GoldScalper EA

**Status:** OWNER-APPROVED — 2026-12-26  
**Policy ID:** GOV-01 Revised  
**Owner:** Project Owner  
**Scope:** All pull requests and repository changes. This policy governs review and acceptance only; it does not change trading strategy, parameters, architecture contracts, or technical acceptance criteria.

## 1. Decision

GoldScalper EA is operated by one Project Owner with ChatGPT supporting implementation and technical audit. The project does not require an external review team. Therefore, a non-author human approval is not a mandatory merge gate.

This policy supersedes earlier governance text that required at least one approval from a non-author reviewer or an independent audit team as a universal prerequisite for every PR.

## 2. Mandatory quality controls

Every non-trivial PR must satisfy all applicable controls:

1. **Exact-SHA scope review:** record exact base and head SHA; inspect the complete changed-file list and diff.
2. **Automated CI:** all required checks for the exact PR head must complete successfully. A push-event run is not a substitute for a required PR-event check when the workflow is configured to require that event.
3. **Technical audit:** ChatGPT Audit Chat reviews the exact snapshot against approved ADRs, specifications, Owner decisions, tests, and evidence. Findings must include stable IDs, severity, locations, evidence, disposition, and residual risk.
4. **Build/audit separation:** Build Chat implements changes. Audit Chat does not modify source, strategy, parameters, ADR/specification/governance decisions, or PR state. Audit Chat may publish append-only audit-report documentation only, under its separately defined permission.
5. **Owner acceptance:** the Project Owner reviews the audit result, unresolved findings, CI evidence, and scope, then explicitly accepts or rejects the PR.
6. **Explicit merge authorization:** no PR is merged unless the Project Owner explicitly instructs the merge after the final verification.

## 3. ChatGPT audit status and limitations

- ChatGPT technical audit is an independent technical check within this project workflow, but it is not a GitHub human reviewer, GitHub account, Code Owner approval, or external certification.
- ChatGPT must not submit or represent an `APPROVE` review on behalf of a human reviewer.
- Audit conclusions apply only to the exact SHA inspected. Any new commit requires impact assessment and, where material, a new exact-SHA review.
- CI, static inspection, Python tests, MQL5 include lint, MetaEditor compilation, MT5 runtime, Strategy Tester, and forward/demo evidence are distinct evidence classes. One cannot be substituted for another.

## 4. PR acceptance checklist

A PR is eligible for Owner acceptance only when:
- [ ] The PR is open and targets the intended base branch.
- [ ] Base SHA, Head SHA, changed files, and diff are recorded.
- [ ] No out-of-scope or unauthorized strategy/parameter changes are present.
- [ ] All applicable CI checks pass on the exact Head SHA.
- [ ] Technical audit has no unresolved blocking finding; any accepted residual risk is explicitly recorded by the Owner.
- [ ] Required environment-specific evidence is supplied where applicable.
- [ ] The Owner explicitly records acceptance and separately authorizes merge.

A technically mergeable PR or green CI is not, by itself, Owner acceptance.

## 5. Branch protection baseline

Where GitHub branch protection or rulesets are available, require:
- Pull requests before merge.
- The applicable CI check (currently `python-and-source-lint`) to pass.
- Branches to be up to date before merge where the project uses that control.
- Force pushes and branch deletion to be blocked on protected governance branches.

Do **not** require a non-author approval or Code Owner review as a mandatory gate under this single-owner policy. CODEOWNERS may remain useful for ownership metadata, but its review requirement must not be enabled as a required check.

The GitHub integration may not have administrative permission to configure branch protection. Treat each setting as **UNVERIFIED** until inspected in GitHub repository settings. Never claim that a rule is active merely because this policy documents it.

## 6. Roles

- **Project Owner:** sole authority for strategy decisions, risk acceptance, final PR acceptance, and merge authorization.
- **Build Chat:** implementation, tests, and repository-wide synchronization.
- **Audit Chat:** exact-SHA technical audit and append-only audit-report publication only; no source or governance implementation.
- **GitHub Actions:** automated CI evidence.
- **MT5 Operator (Project Owner):** MetaEditor, terminal, Strategy Tester, and environment-specific evidence.

## 7. Supersession and transition

This policy supersedes conflicting non-author-review requirements in older governance documents. Historical audit reports and historical decisions remain immutable and must not be rewritten.

PR #10 incorporated this policy into the governance base branch on 2026-12-26 (merge commit `1c210dcbc0613b675a144d70f3c09fd5fd38e55797ae1792bac946ff7f720fb2`). Apply this policy prospectively to subsequent PR acceptance and review decisions. GitHub administrative settings are a separate operational control and remain UNVERIFIED until inspected directly; their unverified status does not reinstate the superseded non-author approval requirement. This policy does not automatically approve, merge, or close any other PR. Existing PR-specific technical findings and evidence requirements remain in force.

## 8. Owner approval record

Approved by the Project Owner in ChatGPT conversation on 2026-12-26: adopt a simplified owner-led review process with ChatGPT technical audit, automated CI, exact-SHA scope verification, explicit Owner acceptance, and explicit merge authorization; no external human reviewer is required as a routine gate.
