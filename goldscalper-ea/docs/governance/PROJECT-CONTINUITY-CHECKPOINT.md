# GoldScalper EA — Project Continuity Checkpoint

**Checkpoint date:** 2026-12-24  
**Purpose:** Single continuity reference for new Build Chat and Audit Chat conversations.  
**Repository:** https://github.com/yudhaforex88-cmyk/goldscalper-ea  
**Canonical operating model:** [Build–Audit Chat Operating Model](build-audit-chat-operating-model.md).

> At the start of every project conversation, read this checkpoint, then verify live GitHub state (PR HEAD, CI, branch protection, reviews) before making recommendations or changes. This checkpoint is a decision baseline, not a substitute for live verification.

## 1. Current repository and PR baseline

| Item | Verified baseline at checkpoint preparation |
|---|---|
| Active documentation PR | PR #8 — Open / Draft / not merged |
| PR #8 branch | `docs/b1-account-clock-design` |
| PR #8 base | `docs/g22-document-control` |
| PR #8 base SHA | `3d7bf1c193992c21afb48b4eb1d128478646c29a2dfaacd7894ce3d0964f90ac` |
| PR #8 head before this governance update | `138489b68fed0080dc4bca14df2357d3a0f9853b22a10141cd03410b57f9ec20` |
| PR #8 CI on that pre-update head | Push run #380 SUCCESS; PR run #381 SUCCESS |
| Parent governance PR | PR #7 — Open / Draft / not merged |
| PR #7 branch/head | `docs/g22-document-control` at `3d7bf1c193992c21afb48b4eb1d128478646c29a2dfaacd7894ce3d0964f90ac` |
| PR #7 base | `fix/g22-independent-review-remediation` at `16647cd1224dae958a181080a1bf40e30bcc214395e5f5063d6942ad4f1280b6` |

**Important:** This checkpoint is included in the current PR #8 documentation update. The final Head SHA and CI runs for that update must be read from live GitHub after the commit. Runs #380/#381 prove only the pre-update HEAD above.

## 2. Active two-chat operating model — Owner-approved 2026-12-24

The Project Owner approved two separate ChatGPT conversations:

### Chat 1 — Build & Development
- Architecture & Implementation Coordinator.
- Owns approved specification, ADR/document synchronization, implementation planning, source/test changes, PR preparation, CI coordination, and remediation.
- Must not self-certify its own changes as audited.

### Chat 2 — Technical Audit & Review
- Technical Reviewer.
- Read-only against repository and GitHub project state.
- Reads exact Base SHA and Head SHA, inspects actual diff/source/spec/tests/CI/evidence, and creates dated reports.
- Cannot change source, files, branches, PR metadata, reviews, or merge state.
- Cannot decide strategy/policy or accept risk for the Owner.

### Independence boundary
The two chats provide context and permission separation but may use the same ChatGPT model/service. Their review is an **Internal Technical Review — Two-Chat Separation**, not an external or third-party independent audit. External AI audit is no longer a mandatory dependency under the Owner-approved workflow. Historical external reports remain immutable and useful as prior finding inventories.

Canonical workflow and handoff contract: `docs/governance/build-audit-chat-operating-model.md`. The canonical role/RACI matrix is `docs/governance/project-roles-and-workflow.md`.

## 3. Current PR #8 audit/remediation status

- Claude's historical report dated 2026-12-24 audited pre-remediation HEAD `20cbfd1a4a26e84ee1b238c1951b01aa9eb07d791d564d512b7fcf76b33a23e4` and returned FAIL with F-01..F-13. Do not overwrite or describe that report as a verdict on later HEADs.
- Project Owner approved the five policy recommendations F-01, F-02, F-03, F-06, and F-08 on 2026-12-24. They were recorded through A11 and related documents before this checkpoint update.
- The documentation remediation on pre-update HEAD `138489b68fed0080dc4bca14df2357d3a0f9853b22a10141cd03410b57f9ec20` changed 15 documentation files; no MQL5 source files changed.
- Push CI #380 and PR CI #381 both completed SUCCESS on that pre-update HEAD.
- The new two-chat workflow means a fresh Audit Chat review is the next technical review gate; an external Claude re-audit is not mandatory.
- Findings F-01..F-13 must be re-evaluated against the current post-update HEAD. A prior finding is not automatically OPEN or VERIFIED for a different SHA.
- The PR must remain Draft until the Audit Chat report, Owner dispositions, and exact-HEAD validation are recorded. Do not merge solely because CI passes or GitHub says mergeable.

## 4. Owner-approved strategy/architecture decisions — do not contradict

### ARCH-01 / A08 — cross-broker portability
- GoldScalper targets supported MT5 brokers; Exness is a sample development/smoke-test/evidence environment only.
- Broker identity, historical server-time/DST, logical-symbol mapping, active symbol/account specifications, sessions, and dated schedule exceptions are runtime facts or validated versioned profiles.
- Profiles are data/adapters, not strategy branches or universal defaults.
- Unknown/stale/partial/conflicting required metadata blocks dependent new exposure and preserves safe protective management.
- B1 acceptance requires cross-broker evidence; Exness-only smoke testing is insufficient.

### G-02 / A09 — UTC trading day
- EA trading-day basis is UTC; boundary 00:00:00 UTC inclusive.
- Historical broker server-time/DST conversion requires explicit validated versioned profiles.
- Swap rollover is independent; it does not reset the EA daily counter or release DAILY_LOCK.

### G-06 / A10–A11 — sessions, spread, margin
- London 08:00–17:00 Europe/London and New York 08:00–17:00 America/New_York; weekday-only union.
- Normalize supported gold-symbol spread by quote currency and mass unit to USD/troy ounce before applying the absolute 0.30 USD/oz cap.
- Relative spread `<= 0.25 ATR_M5` only when G-01 is valid.
- Projected margin level `>= 300%`; OrderCheck must return true with retcode 0.
- Unknown/invalid required metadata blocks new exposure and preserves protective management.

### G-21 / A09–A11 — weekly interruption and DAILY_FLATTEN
- Block new OP1 entries and pending fills at the earlier of Friday 19:00 UTC or 60 minutes before the validated final session close before a weekly/holiday interruption.
- Cancel OP2/OP3 before same-tick fill; flatten only EA-owned positions on the active managed symbol 60 minutes before that close.
- Friday CLOSED and dated early close use the last validated session.
- Continuous/24-7 symbols require a separate Owner weekly-break policy; do not invent a close time.
- Hold the entry/fill block through the interruption until the next validated weekly open.
- DAILY_FLATTEN closes per-OP net P/L < 0 or UNKNOWN; incomplete/unverifiable cost allocation is UNKNOWN.

**G-01 remains OPEN** and gates activation of ATR-relative spread. Other G-series decisions remain as recorded in `docs/decisions/strategy-decision-register.md`.

## 5. Required evidence boundaries

Keep these as separate evidence types:
- Repository/static review.
- Python/unit/regression tests.
- GitHub CI.
- MetaEditor compile.
- MT5 runtime/parity.
- MT5 Strategy Tester.
- Forward/demo validation.
- Project Owner acceptance.

CI does not prove MetaEditor compile or runtime behavior. Documentation review does not prove implementation. No test is PASS unless it was actually run on the identified source/configuration/environment. Mark unavailable checks NOT TESTED or NOT VERIFIED.

## 6. Audit finding dispositions

Use the canonical vocabulary:
- OPEN — unresolved.
- FIXED — Build Chat reports a change; Audit Chat has not verified it.
- VERIFIED — Audit Chat checked acceptance criteria on the new exact SHA.
- ACCEPTED RISK — explicit Owner acceptance of a named risk.
- FALSE POSITIVE — not supported by evidence, with reasoning.
- NOT TESTED — required test was unavailable or not run.

Audit reports/evidence under `docs/audit/**` are append-only. New internal reviews use new dated files, for example `docs/audit/chat-technical-review-pr-8-YYYY-MM-DD-<head-sha12>.md`. Never rewrite Claude's report or other historical reports.

## 7. Repository workflow and sequence

1. Verify live PR #8/#7 metadata, current branch HEADs, CI, review state, and branch protection.
2. Complete Chat Audit initial review of the exact current PR #8 HEAD; check F-01..F-13 and any newly discovered issues.
3. Build Chat reconciles each finding; Owner decides strategy/risk matters; Build Chat remediates accepted findings.
4. Run CI/tests on new exact HEAD and publish a new Audit Chat handoff.
5. Audit Chat re-reviews exact SHA and records a new dated report.
6. Owner reviews findings and acceptance gates, then authorizes PR #8 status/merge action.
7. Since PR #8 is based on PR #7's head branch, re-check and review PR #7 against its new exact HEAD after PR #8 changes are incorporated.
8. Start `build/b1-account-clock` only after the documentation baseline/dependencies are accepted and the B1 implementation plan is reconciled to ADR-002 and the Owner-approved amendments.

Do not merge or bypass configured branch protection/required checks. Branch protection and required-check settings must be verified from live repository settings; prior inability to read settings is not proof that protection is enabled or disabled.

## 8. Engineering Foundation Status

- PR #8 documentation remediation: **IN PROGRESS / DRAFT** at checkpoint preparation.
- Governance update on the Build–Audit two-chat model is included in this PR #8 branch; fetch its final exact HEAD and CI before use.
- PR #8 is documentation-only unless the changed-file list proves otherwise; do not modify MQL5 source as part of this governance update.
- External independent re-audit is not a mandatory dependency under the new Owner-approved process. Internal Audit Chat review is required.
- Branch protection/required-check configuration remains **NOT VERIFIED** until live settings are inspected.
- MetaEditor/MT5 runtime/Strategy Tester gates remain separate and NOT TESTED unless exact environment evidence is supplied.

## 9. Trading Strategy Implementation Status

**INCOMPLETE / SKELETON.** B1 source implementation has not started. It remains gated on acceptance of the documentation baseline and reconciliation of the implementation plan. G-01 ATR definition remains OPEN and gates activation of ATR-relative spread. CI/documentation acceptance does not prove MetaEditor compile, MT5 runtime, Strategy Tester, cross-broker operation, profitability, or trading readiness.

## 10. New-session startup protocol

### Build Chat
1. Read this checkpoint and `build-audit-chat-operating-model.md`.
2. Verify current GitHub PRs/branches/HEADs, CI and repository rules.
3. Read the applicable ADR/spec and Owner-approved decisions.
4. State the current verified project position and next bounded change before editing.
5. Prepare an exact-SHA handoff for Audit Chat when the PR/milestone is ready.

### Audit Chat
1. Read this checkpoint and the Build–Audit Chat Operating Model.
2. Confirm the exact repository, PR, Base SHA and Head SHA directly from GitHub.
3. Perform an initial read-only review before relying on Build Chat's conclusion or historical auditor conclusions.
4. Inspect relevant ADR/spec, actual diff/source, tests, CI and evidence.
5. Produce a dated evidence-based report; do not alter repository state.
6. Mark missing execution evidence NOT TESTED / NOT VERIFIED.

**Continuity rule:** Update this file after every material Owner decision, PR state change, exact HEAD change, CI result, audit disposition, or gate change. This file is the living handoff; dated audit/evidence records remain immutable.

## 11. PR #8 spread-unit and ADR-summary remediation — 2026-12-24

**Build remediation status: FIXED / exact-HEAD Audit Chat re-review pending.**

- Remediation branch: `docs/b1-account-clock-design`.
- Last substantive remediation commit (spread test wording correction): `bd90600a0fc7de736f78c36a926892df3bc0e4bfe24352d9dac38ca619b6dc54`. The checkpoint and any subsequent metadata-only updates may advance the branch; always take the Audit Chat target Head SHA from live PR #8 metadata.
- Parent governance update remains `ba369ef2c0ab92adb763f2e1d722c7e39e857a411d83648a058cad768ffb8a11`.
- PR #8 remains Open / Draft / not merged. Do not change this status until exact-HEAD CI, Audit Chat review, Owner disposition and applicable repository gates are satisfied.

### AUD-PR8-01 — spread dimensional consistency

Build remediation updated:
- `docs/superpowers/specs/2026-12-24-b1-account-clock-specification.md`
- `docs/adr-002-alur-logika.md` §5.5
- `docs/amendments/ADR-002-A11-weekly-break-daily-unknown-gold-spread-units.md`
- `tests/scenarios.md`

Normative distinction:
- Absolute spread is compared in normalized USD/troy-ounce domain against the unchanged inclusive 0.30 USD/oz cap.
- Native spread points are `(Ask-Bid)/SYMBOL_POINT` in native quote-price units.
- A normalized USD/oz cap must be converted back to native quote-price units before deriving any points-equivalent cap. Direct division of USD/oz by native `SYMBOL_POINT` is prohibited.
- Relative spread remains native `(Ask-Bid)/ATR_M5`, gated by OPEN G-01.
- Added scenarios 26–31 for USD/kg (1,000 grams/kg), non-USD FX conversion, point-size variation, equality boundary, inverse cap conversion, and invalid conversion metadata.

### AUD-PR8-02 — ADR summary synchronization

- Replaced the stale §11 provisional/default summary with an index to the Strategy Decision Register and explicit incorporated/OPEN status summary.
- Updated G-06 summary for all supported gold symbols, quote-currency and mass-unit normalization, weekday session union, and correct native-points semantics.
- Updated Strategy Decision Register G-06 record to A10/A11 and the same normalized-unit contract.
- Corrected A11 §5 points wording and §7 incorporated-status contradiction.
- Locked parameter inventory v0.1, optimizer ranges/steps, CSV schema, Owner thresholds and MQL5 source were not changed.

### Validation boundary

- Documentation edits only; no `.mq5` or `.mqh` changes.
- Exact-HEAD CI for the final PR head must be retrieved from live GitHub immediately before Audit Chat handoff. Earlier runs #393–#396 refer to earlier heads and must not be reused as final-head evidence.
- Automated MQL5/MT5 execution is not part of this documentation remediation and remains NOT TESTED.
- Audit Chat must read exact Base SHA `3d7bf1c193992c21afb48b4eb1d128478646c29a2dfaacd7894ce3d0964f90ac` and the live PR #8 Head SHA at handoff time, inspect the actual diff and test scenarios, and issue a new dated report. Build Chat must not self-certify closure.



## 12. PR #8 immutable audit-history lint remediation — 2026-12-25

**Checkpoint status: OWNER APPROVED / POLICY CHANGE NOT YET IMPLEMENTED.**

### Exact repository state at this checkpoint

- Repository: `yudhaforex88-cmyk/goldscalper-ea`.
- PR: #8 — Open / Ready for Review / Not merged.
- Base branch: `docs/g22-document-control`.
- Base SHA: `3d7bf1c193992c21afb48b4eb1d128478646c29a2dfaacd7894ce3d0964f90ac`.
- Head branch: `docs/b1-account-clock-design`.
- PR HEAD verified from live GitHub: `ce99f9cf1ac949d8dbc32d9d3cf5eaac03a7642dc1a7b8320b16779d17992fba`.
- Latest Audit Chat report: `docs/audit/chat-technical-re-review-pr-8-f01-f02-2026-12-25-3f251457e65a.md`.
- Report publication commit: `ce99f9cf1ac949d8dbc32d9d3cf5eaac03a7642dc1a7b8320b16779d17992fba`.
- Reviewed substantive snapshot: `3f251457e65a2092868529883cf552113e849cdb41d53f2beda93e27f64081fe`.
- Audit findings AUD-PR8-F01-F02-01 and AUD-PR8-F01-F02-02 are VERIFIED/CLOSED at that substantive snapshot. Do not reopen without new evidence.

### CI evidence and blocking failure

- Push CI #431, run ID `51741174719`, completed SUCCESS on report-publication HEAD `ce99f9cf...`; documentation lint and automated tests passed.
- Pull Request CI #432, run ID `51741178166`, completed FAILURE on the same HEAD; documentation lint failed and tests were skipped.
- Earlier PR CI #430, run ID `51740556475`, failed on substantive snapshot `3f251457...` for the same immutable-history reason.
- Workflow difference: push lint compares against `BEFORE_SHA`; PR lint compares against the trusted Base branch and scans the full commit range since that Base. Therefore the historical violation remains visible to PR lint even though later push runs pass.

### Root cause — historical audit report edited after first creation

The file below was added and then edited twice within the PR history:

`docs/audit/chat-technical-review-pr-8-f01-f02-a12-2026-12-25-4a785b8a07a4.md`

- Initial addition commit: `7e85161b9028`.
- Subsequent erratum edit: `c95dfb5c5944`.
- Subsequent Owner-handoff edit: `6eafe39500dc`.
- Current Git blob ID observed at this checkpoint: `6ddd478a5229e961d291a01a2b1cabed70caf674e508987125b80b53b0cac492`.

The linter function `check_new_audit_file_history()` allows a protected audit file's first addition but flags every later modification/deletion in the scanned range. This is a pre-existing history-policy violation, not a defect in the newest append-only report. The newest report is a separate newly added file and must remain unchanged.

### Project Owner decision — approved 2026-12-25 in this Build Chat

The Project Owner approved a narrowly bounded legacy exception for this one historical audit path and the two already-identified edit commits only:

- Path: `docs/audit/chat-technical-review-pr-8-f01-f02-a12-2026-12-25-4a785b8a07a4.md`.
- Permitted historical edit commits: `c95dfb5c5944` and `6eafe39500dc`, following initial addition `7e85161b9028`.
- The implementation must pin the final file content using a verified SHA-256 digest, not merely rely on the Git blob ID above.
- The exception must be loaded from trusted Base history (not candidate-controlled content), be restricted to this exact path and exact historical commits, and must not grant permission for future edits.
- All other audit/evidence history enforcement remains active. New corrections must be separate dated files.

This is an explicit exception to the immutable-history lint policy, not permission to rewrite or delete the historical report. Record the approval in the policy change rationale and identify the exact Owner approval date/context. Do not broaden the exception or shift the global policy baseline.

### Next Build Chat actions

1. Reconfirm live PR #8 Base and HEAD before editing; this checkpoint commit itself may advance HEAD.
2. Calculate and independently verify the exact SHA-256 of the current historical report bytes.
3. Implement the narrow trusted-base exception for the one path and the two named legacy edit commits only. Keep the general append-only rule unchanged for all other files and future commits.
4. Add focused tests proving:
   - the two named legacy commits are tolerated only for the pinned path and pinned final digest;
   - a different commit touching the same path fails;
   - another audit file modified after addition fails;
   - audit-file deletion fails;
   - candidate-branch edits to the trusted policy/allowlist cannot authorize themselves.
5. Run local documentation lint and the complete automated test suite.
6. Push the remediation and require both Push CI and PR CI SUCCESS on the same resulting exact HEAD.
7. Verify A11/A12 and the historical audit report bytes remain unchanged; verify no source, strategy, locked parameter inventory, optimizer, or CSV changes.
8. Give Audit Chat an exact-SHA follow-up handoff with Base SHA, resulting Head SHA, remediation commit, changed files, root-cause explanation, and both CI run IDs/results.

### Non-negotiable boundaries

- Do not amend, rewrite, delete, or overwrite the historical audit report or its commits.
- Do not modify A11 or A12, ADR-002, Owner-approved strategy decisions, MQL5 source, parameter inventory v0.1, optimizer ranges/steps, or CSV schema.
- Do not bypass documentation lint or weaken immutable-audit enforcement globally.
- Do not merge PR #8 and do not start B1 source implementation.
- Audit Chat remains read-only for code, policy, branch and PR changes; its narrow publication permission remains append-only audit-report documentation only.
- Project Owner retains authority over policy changes, acceptance, merge and release.

**Current gate:** Owner-approved narrow legacy exception is pending implementation and exact-SHA Audit Chat follow-up. No remediation commit exists yet. PR #8 remains unmerged; B1 source implementation remains blocked.
