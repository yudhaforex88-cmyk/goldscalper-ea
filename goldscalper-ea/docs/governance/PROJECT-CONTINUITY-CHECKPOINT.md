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


## 13. PR #8 immutable audit-history lint remediation — implementation checkpoint (2026-12-25)

**Owner authorization:** Project Owner approved the narrowly scoped legacy exception described in §12. This section records implementation status; it does not grant merge or source-implementation authority.

### Trusted policy baseline

The exception manifest and linter support were introduced on the PR #8 base branch, docs/g22-document-control, so PR #8 reads the exception from trusted Base history rather than from its candidate branch.

- Current base branch HEAD at this checkpoint: ae207978704e97fb2fa92b0cd28292a794ecfc713a83731e37cf81c5a3cdb14b.
- PR #7 remains Open / Draft / not merged. Its head branch is also PR #8's base branch; no merge was performed.
- Immutable exception manifest: docs/audit/legacy-history-exceptions-2026-12-25.json.
- Manifest blob SHA: ff7c7b1c7f9d870c141e7d16b3901f594e21427764b46dca14efbef08ede950d.
- Manifest is a newly added audit-policy record. Once present in the PR #8 Base, modifications/deletion are rejected by the general append-only rule.
- Trusted-base loader reads the manifest using git show with the Base ref; candidate working-tree contents cannot authorize themselves.

### Exact one-time legacy exception

- Historical report path: docs/audit/chat-technical-review-pr-8-f01-f02-a12-2026-12-25-4a785b8a07a4.md.
- Initial addition: 7e85161b90282d7ab2a1b2d4c66b27983e054b0a9c78f30c2af276a786017725.
- Permitted historical edit 1: c95dfb5c594433c227119670d5b37a95bc4cfe1ba293e0c53c43210276e0051b.
- Permitted historical edit 2: 6eafe39500dc2527d22023c7f6f6534f6e2343a57ddc34df332117bccb0cc7e8.
- Final report byte SHA-256: b41ec3c429f9eb596c57faee4d7f3b2f27705d07bf697993a0bc8793c1b4c38d.
- No future edit is authorized. Any future correction must be a separate dated audit file.
- All other audit/evidence additions, modifications and deletions remain subject to the original append-only enforcement.

### Linter and regression coverage

The trusted-base branch contains:
- scripts/lint_docs.py: loads legacy exception metadata only from the trusted Base ref; requires the exact initial-addition commit, exact two permitted modification commits, and exact final content SHA-256; rejects any additional edit or deletion.
- tests/python/test_lint_docs.py: adds regression coverage for the exact historical exception, unlisted later edits, wrong digest, deletion, unrelated audit-file modification, trusted-Base loading, candidate self-authorization rejection, and exception-manifest immutability.

The PR #8 branch was synchronized to the same linter and test-file blobs:
- Linter blob: ab11f5ff28f63315cdf38164e928fd8e70ff6c551659e6b3be893b6bf98c4586.
- Test blob: 68dd2c3f8cc1ff53ab1710826804ab84a9a768270c53c07a48dd4109ad242a91.
- PR #8 synchronization commits: a86d5109405ec7cdc4aac67755b547bd41240aa936b2631b15be8aa99c02f739 and 6bbd7fb3dbf8ad131801ea1bb50d3a498bf6dfc04c9ffb3f9549f835658f90f0.

### Validation on the trusted-base branch

At base HEAD ae207978704e97fb2fa92b0cd28292a794ecfc713a83731e37cf81c5a3cdb14b:
- Push CI #440 — run ID 51751671124 — SUCCESS.
- Pull Request CI #441 — run ID 51751677948 — SUCCESS.
- Both jobs passed Python syntax, MQL5 include dependency lint, documentation/immutable-history/change-impact lint, and the complete automated test suite.

### PR #8 status and next gate

- PR #8 branch remains docs/b1-account-clock-design.
- PR #8 candidate HEAD before this checkpoint update: 6bbd7fb3dbf8ad131801ea1bb50d3a498bf6dfc04c9ffb3f9549f835658f90f0.
- Its current base branch ref is docs/g22-document-control at ae207978704e97fb2fa92b0cd28292a794ecfc713a83731e37cf81c5a3cdb14b. The PR API's stored base SHA may still show the earlier merge-base snapshot; use the live branch ref and CI's fetched Base ref for exact review.
- Earlier PR #8 Push CI #433 SUCCESS and PR CI #434 FAILURE refer to the pre-exception Base state and are not final validation for this remediation.
- A new PR #8 branch commit is required to trigger exact-HEAD Push CI and PR CI against the updated trusted Base. Both must succeed on the same final Head SHA.
- Reconfirm the historical report blob, A11 and A12 blobs, changed-file scope, and CI logs before Audit Chat handoff.
- Audit Chat must re-review the resulting exact Base/Head SHA. Build Chat must not declare any audit finding VERIFIED/CLOSED.

### Integrity baseline

- Historical report Git blob remains 6ddd478a5229e961d291a01a2b1cabed70caf674e508987125b80b53b0cac492; byte SHA-256 remains pinned above.
- A11 blob remains c50525cd94cc9ce315148fece8c99fff5dcad1539813aa6c3d86f76aa773973d.
- A12 blob remains 235633255df3e5b2560d5cfceddcc21c41f2c3dbc09df2ef7465a1a36bbba27c.
- No MQL5 source, strategy, locked parameter inventory v0.1, optimizer range/step, or CSV schema change was made by this lint remediation.
- No merge, B1 source implementation, or release is authorized.


## 14. PR #8 immutable audit-history lint remediation — exact-HEAD validation (2026-12-25)

This section supersedes the pending-validation note in §13.

### Exact validated repository pair

- Trusted Base branch: docs/g22-document-control.
- Live Base branch HEAD: ae207978704e97fb2fa92b0cd28292a794ecfc713a83731e37cf81c5a3cdb14b.
- Candidate branch: docs/b1-account-clock-design.
- Exact validated candidate HEAD: b24a7ceee125dc8ea7d9c647cf7e41c012727fe2e7514043f1b12803c53a724e.
- PR #8 remains Open / Ready for Review / Not Merged.
- PR #7 remains Open / Draft / Not Merged.
- GitHub PR event metadata and merge-base still report 3d7bf1c193992c21afb48b4eb1d128478646c29a2dfaacd7894ce3d0964f90ac. The PR workflow explicitly fetched origin/docs/g22-document-control, and the live branch ref was ae207978704e97fb2fa92b0cd28292a794ecfc713a83731e37cf81c5a3cdb14b. Use the live branch HEAD as the trusted policy Base for exact-SHA review, and record the PR event's merge-base metadata as a separate reference.

### Exact-HEAD CI

Both runs validated candidate HEAD b24a7ceee125dc8ea7d9c647cf7e41c012727fe2e7514043f1b12803c53a724e:

- Push CI #445 — run ID 51751915526 — SUCCESS.
- Pull Request CI #446 — run ID 51751923926 — SUCCESS.
- Both jobs completed Python syntax validation, MQL5 include dependency lint, documentation/immutable-history/change-impact lint, and the automated test suite.
- Automated tests: 97 passed.
- PR CI logs confirm the workflow fetched origin/docs/g22-document-control and reported documentation lint passed.

### Remediation outcome

- The exact trusted-base exception was loaded from the Base branch, not from candidate content.
- The historical report remained byte-identical: Git blob 6ddd478a5229e961d291a01a2b1cabed70caf674e508987125b80b53b0cac492; SHA-256 b41ec3c429f9eb596c57faee4d7f3b2f27705d07bf697993a0bc8793c1b4c38d.
- A11 remains blob c50525cd94cc9ce315148fece8c99fff5dcad1539813aa6c3d86f76aa773973d.
- A12 remains blob 235633255df3e5b2560d5cfceddcc21c41f2c3dbc09df2ef7465a1a36bbba27c.
- The linter and regression test files are byte-identical between the live Base branch and candidate branch.
- No MQL5 source, strategy, locked parameter inventory v0.1, optimizer ranges/steps, or CSV schema was changed by this remediation.
- No PR was merged. No B1 source implementation or release was started.

### Remaining governance gate

The immutable-history lint remediation is technically passing on the exact candidate HEAD above. It is not an Audit Chat disposition or Project Owner merge decision. Audit Chat must re-review the exact Base/Head pair and report its findings. PR #8 remains unmerged until all required audit, Owner, reviewer, and repository gates are satisfied.


## 15. PR #8 immutable audit-history lint — Audit Chat follow-up and low-finding remediation (2026-12-25)

### Exact audit review and publication record

- Trusted Base branch: `docs/g22-document-control`.
- Live Base HEAD: `ae207978704e97fb2fa92b0cd28292a794ecfc713a83731e37cf81c5a3cdb14b`.
- Candidate branch at follow-up audit: `docs/b1-account-clock-design`.
- Candidate HEAD reviewed by Audit Chat: `f443a991a16a36f9caaea7e4468370680fd5e02894e829698b762839eddfe1b0`.
- PR metadata merge-base: `3d7bf1c193992c21afb48b4eb1d128478646c29a2dfaacd7894ce3d0964f90ac`; this remains distinct from the live trusted Base HEAD.
- Audit Chat disposition: **PASS WITH NON-BLOCKING FINDINGS**.
- Append-only audit report: `docs/audit/chat-technical-follow-up-review-pr-8-immutable-history-2026-12-25-f443a991a16a.md`.
- Audit report-only publication commit: `2c783b591e1753eab680bf550ddd2386d17f5e8933edd490d548d5b0524fd807`.
- On that publication commit, Push CI #449 (run ID `51761220576`) and PR CI #450 (run ID `51761227396`) both completed SUCCESS; each run executed Python syntax validation, MQL5 include dependency lint, documentation/immutable-history/change-impact lint, and the test suite (97 passed).

### Audit findings requiring follow-up

- `AUD-PR8-IH-01`: add a dedicated regression test proving deletion of the trusted legacy exception manifest is rejected.
- `AUD-PR8-IH-02`: add parser negative tests for duplicate paths, duplicate permitted commit IDs, unsupported versions, missing required entry fields, malformed field types, and exact-path isolation between report A and report B.
- `AUD-PR8-IH-03`: this checkpoint entry records the prior exact-SHA review and publication CI evidence without rewriting earlier history.

### Build remediation status

The Build Chat is addressing the findings through append-only changes to the regression test file and this checkpoint only. The trusted Base manifest, linter implementation, historical audit report, A11, A12, strategy, parameters, CSV schema, optimizer ranges, and MQL5 source remain outside the authorized change scope. No audit finding is considered VERIFIED/CLOSED until Audit Chat re-reviews the new exact Base/Head pair. PR #8 remains unmerged.


## 16. PR #8 legacy exception manifest parser hardening (2026-12-25)

### Owner authorization and scope

- Project Owner explicitly authorized a limited change to `scripts/lint_docs.py` to enforce fail-closed validation of the trusted legacy exception manifest.
- The parser now requires a JSON object, an integer version exactly equal to 1 (boolean values are rejected), and the required top-level `exceptions` array.
- Each exception must be an object containing all four required fields. Field types are checked explicitly without coercing arbitrary values to strings. Commit IDs and content digests retain strict lowercase 64-character hexadecimal validation.
- Duplicate paths, duplicate permitted commit IDs, conflicting initial/permitted commits, non-protected paths, and malformed schema values remain rejected.
- The trusted Base manifest itself was not modified.

### Implementation and regression tests

- Parser implementation commit: `e427c351bea7dbdbcc87895fc3cb489196659a57872441dc4f69b6b2af7089f4`.
- Regression-test commit: `2d2a91468e81b66383d513a995d47fe89c45c2b4e56652d66e597f8d2233c5be`.
- New tests cover missing top-level `exceptions`, invalid version types/values (including booleans), non-array `exceptions`, non-object entries, and missing/malformed required fields, in addition to the previously added duplicate-path/commit and report A/report B isolation cases.
- Push CI #454 (run ID `51808275758`) completed SUCCESS on candidate HEAD `2d2a91468e81b66383d513a995d47fe89c45c2b4e56652d66e597f8d2233c5be`. Python syntax validation, MQL5 include dependency lint (28 files), documentation/immutable-history lint, and pytest all passed; test result: 119 passed.
- Pull Request CI for this exact candidate SHA is still pending and must be confirmed before the final audit handoff.

### Protected evidence integrity

- Historical report Git blob remains `6ddd478a5229e961d291a01b2a1cabed70caf674e508987125b80b53b0cac492`; expected raw-content SHA-256 pin remains `b41ec3c429f9eb596c57faee4d7f3b2f27705d07bf697993a0bc8793c1b4c38d`.
- A11 blob remains `c50525cd94cc9ce315148fece8c99fff5dcad1539813aa6c3d86f76aa773973d`.
- A12 blob remains `235633255df3e5b2560d5cfceddcc21c41f2c3dbc09df2ef7465a1a36bbba27c`.
- Trusted Base manifest blob remains `ff7c7b1c7f9d870c141e7d16b3901f594e21427764b46dca14efbef08ede950d`.
- No historical audit report, A11/A12, strategy, parameters, CSV schema, optimizer ranges, or MQL5 source was modified.
- The exact final checkpoint candidate and matching Push/PR CI results must be appended as a subsequent entry once the checkpoint update itself has passed CI. No audit finding is declared VERIFIED/CLOSED until Audit Chat reviews the final exact Base/Head pair.


## 17. Parser-hardening checkpoint CI confirmation (2026-12-25)

- Candidate HEAD after parser and regression-test implementation: `2d2a91468e81b66383d513a995d47fe89c45c2b4e56652d66e597f8d2233c5be`.
- Push CI #454 (run ID `51808275758`) on that exact candidate completed SUCCESS with 119 tests passed; Python syntax, MQL5 include dependency lint, and documentation/immutable-history lint all passed.
- The checkpoint update recording this validation was committed as `5110748e5d2262eaa5037a0594c85d15aa77a8d884c0c01e1b1c3b2ac44bbdf6`.
- Push CI #455 (run ID `51808355871`) on checkpoint candidate `5110748e5d2262eaa5037a0594c85d15aa77a8d884c0c01e1b1c3b2ac44bbdf6` completed SUCCESS; all validation steps passed and pytest reported 119 passed.
- No Pull Request CI run has yet been observed for either exact candidate SHA `2d2a9146...` or `5110748e...`. The latest PR #8 head is the latter; a PR-event validation on the final exact SHA remains outstanding.
- PR #8 remains Open / Ready for Review / Not Merged. Audit Chat must review the final exact Base/Head pair after required CI evidence is complete. No finding is declared VERIFIED/CLOSED by Build Chat.


## 18. PR #8 immutable-history audit follow-up — INCONCLUSIVE review and remediation (2026-12-26)

### Exact audit record

- Trusted Base branch: `docs/g22-document-control`.
- Exact live Base HEAD at the audit handoff: `ae207978704e97fb2fa92b0cd28292a794ecfc713a83731e37cf81c5a3cdb14b`.
- Candidate branch: `docs/b1-account-clock-design`.
- Exact candidate Head reviewed by Audit Chat: `be24c0502a53586c1e01494bf9d34c64bda430ca231eaa7a8fc8dd5d6878d279`.
- Audit Chat disposition: **INCONCLUSIVE**.
- Append-only audit report: `docs/audit/chat-technical-follow-up-review-pr-8-immutable-history-2026-12-26-be24c050.md`.
- Audit report publication commit: `bc0cbfbc449dca3beac3985661cb6395676451b61869f2320c05867fd99213fc`.

### Audit findings and Build remediation scope

- `AUD-PR8-IH-01`: Audit Chat verified the dedicated manifest-deletion test. It asserts status `D` is rejected by append-only enforcement.
- `AUD-PR8-IH-02`: Audit Chat requested explicit top-level non-object payload cases (`list`, `string`, `null`) and field-specific `ValueError` assertions for all four required entry fields.
- `AUD-PR8-IH-03`: This entry records the exact review pair, CI evidence, missing PR-event evidence, disposition, and audit publication reference without rewriting earlier checkpoint sections.

Build Chat is authorized to change only `goldscalper-ea/tests/python/test_lint_docs.py` and this checkpoint for these findings. The trusted Base manifest, historical audit report, A11, A12, linter implementation, strategy, parameters, ADR, and unrelated governance remain unchanged. No finding is declared VERIFIED/CLOSED by Build Chat.

### CI evidence at the reviewed candidate

- Push CI #456 — run ID `51808447555` — SUCCESS on exact Head `be24c0502a53586c1e01494bf9d34c64bda430ca231eaa7a8fc8dd5d6878d279`.
- Pytest: `119 passed`; Python syntax, MQL5 include dependency lint, and documentation/immutable-history/change-impact lint passed.
- No PR-event workflow run was available for that exact candidate at the time of Audit Chat review. Push CI #456 is not a substitute for PR-event validation. Earlier PR CI #450 belongs to a different SHA and is not applicable.

### Workflow trigger investigation

- The candidate workflow `.github/workflows/ci.yml` declares an unfiltered `pull_request:` trigger, in addition to push and workflow_dispatch.
- The workflow's PR branch path is configured to check out `github.event.pull_request.head.sha` and lint against `origin/GITHUB_BASE_REF`.
- The GitHub Actions lookup for event `pull_request` returned no run for exact candidate `be24c050...`; the corresponding `push` lookup returned Push CI #456.
- The absence is therefore confirmed at the workflow-run lookup level. The available evidence does not establish whether GitHub skipped event delivery, failed to register the event, or suppressed the run for another repository-level reason. Do not claim a definitive root cause without event-history or Actions diagnostics.

### Governance status

- PR #8 remains Open / Ready for Review / Not Merged.
- The exact Head requires a genuine PR-event CI run before the CI evidence gate can be considered complete.
- No history rewrite, force-push, synthetic ref manipulation, merge, B1 source implementation, or release is authorized.
- Audit Chat must re-review the subsequent exact Base/Head pair. Project Owner retains final acceptance and merge authority.
