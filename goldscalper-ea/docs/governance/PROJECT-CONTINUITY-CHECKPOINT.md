# GoldScalper EA — Project Continuity Checkpoint

**Checkpoint date:** 2026-12-23  
**Purpose:** Single continuity reference for every new ChatGPT conversation about GoldScalper EA.  
**Repository:** https://github.com/yudhaforex88-cmyk/goldscalper-ea

> Start every new project conversation by reading this checkpoint, then verify the live GitHub state (PR HEAD, CI, branch protection, reviews) before making recommendations or changes. This checkpoint is a decision baseline, not a substitute for live verification.

## 1. Canonical repository baseline

| Item | Canonical value |
|---|---|
| Active governance PR | PR #7 |
| PR #7 branch | `docs/g22-document-control` |
| PR #7 exact HEAD at checkpoint | `976f828b59ba1a60267ce75b96e69fa77690bac1fbcd977d02dc8fb79802909d` |
| PR #7 base branch | `fix/g22-independent-review-remediation` |
| PR #6 HEAD incorporated as ancestor | `7b38969dd938c597e919f9f4e67df614efb5190f1c28acb748c30fbfa19ac05d` |
| PR #7 status | Open / Draft / NOT approved for merge |

The PR #6 HEAD is an ancestor of the PR #7 checkpoint HEAD (`behind_by = 0`). Re-check the live branch before assuming this remains current.

## 2. Current decisions — do not contradict

1. PR #5, PR #6, and PR #7 remain Draft / not merged until all required gates are closed.
2. No trading strategy, strategy default, parameter value, optimizer range/step, GS-PARAM-HASH-V2 contract, or OPEN strategy decision may be changed without explicit Project Owner approval.
3. Audit reports and evidence under `docs/audit/**` are append-only. Never overwrite historical reports/evidence. Record corrections as new dated files.
4. The `docs/parameter-inventory.md` v0.1 baseline is a reference/audit snapshot, not approval of strategy values, precision, tolerances, or step-grid decisions.
5. Keep architecture/ADR/coding remediation work separate from technical audit. ChatGPT Audit Chat reports exact-SHA findings; implementation changes follow approved Owner disposition.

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
2. **Technical audit:** ChatGPT Audit Chat re-audits exact current PR #7 HEAD, initially `976f828b...`. Review all DOC-01 through DOC-10 findings, especially T5 and T7. Do not reuse prior audit disposition for a different HEAD.
3. **MT5 validation:** Project Owner compiles exact current source/include set in MetaEditor and validates PR #6 CsvWriter / CSV schema 1.1 lifecycle, recording exact commit, SHA-256 hashes, terminal Include target, compile result, and runtime evidence.
4. **F-09 disposition:** F-09 excess-precision clarification remains PROPOSED. Obtain explicit Project Owner decision. If accepted, incorporate it into the canonical ADR/inventory documents through a separately reviewed change; implementation details do not automatically constitute normative approval.
5. **Final acceptance:** Reconcile all independent findings against exact HEAD, verify CI and repository protection, then merge only in the approved sequence.

Until all gates are closed: keep PR #5, #6, and #7 Draft / unmerged.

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

## 8. Governance update — GOV-01 Revised (2026-12-26)

**Current review model:** Owner-Led Review. The Project Owner confirmed that the project operates without an external review team. A non-author human approval is therefore not a mandatory merge gate. The controlling policy is [Owner-Led Review Policy](owner-led-review-policy.md).

Mandatory controls remain exact Base/Head SHA review, complete diff/scope verification, applicable exact-Head CI success, ChatGPT technical audit against approved requirements, documented blocking/residual findings, explicit Owner acceptance, and separate explicit Owner merge authorization. ChatGPT is not a GitHub human reviewer and must not submit or represent a human APPROVE review.

This decision supersedes the non-author approval requirement in the historical T7/branch-protection text in §3 and the earlier startup/acceptance sequence wherever they conflict. Historical statements remain preserved as checkpoint history. GOV-01 Revised became incorporated into the governance base when PR #10 merged on 2026-12-26. Apply the Owner-Led Review Policy to subsequent PR decisions; GitHub administrative settings are a separate control and remain UNVERIFIED until inspected directly.

No existing PR is automatically accepted or merged by this policy. PR-specific technical findings and evidence requirements remain active. The engineering foundation and trading strategy implementation must continue to be reported separately.


## 9. Current continuity overlay — post GOV-01 merge (2026-12-26)

**This section is the current operational overlay and takes precedence over older snapshot statuses above wherever they conflict.** Older sections remain as historical context; do not interpret their PR #7-era status or old mandatory-review language as current.

### 9.1 Governance baseline

- GOV-01 Revised / Owner-Led Review Policy was merged into `docs/g22-document-control` through PR #10.
- PR #10: CLOSED / MERGED on 2026-12-26.
- PR #10 head reviewed by CI: `f15422348f35ca33d5c8e7a04045dd540752f358fbf5f7fd451e745132a45374`.
- Merge commit: `1c210dcbc0613b675a144d70f3c09fd5fd38e55797ae1792bac946ff7f720fb2`.
- The non-author human approval is no longer a mandatory universal merge gate. Do not request it solely to satisfy the superseded policy.
- Mandatory controls remain exact Base/Head SHA and full-diff review, applicable exact-Head CI, ChatGPT technical audit, explicit Owner acceptance, and separate explicit Owner merge authorization.
- ChatGPT Audit Chat is not a GitHub human reviewer and must not submit or claim a formal APPROVE review.
- Branch protection/ruleset settings, including required CI checks and force-push/deletion restrictions, remain **UNVERIFIED**. The policy's incorporation does not prove administrative settings were configured.

### 9.2 Current PR register — last verified 2026-12-26

| PR | Purpose | Verified state | Current handling |
|---|---|---|---|
| #8 | B1 Account & Clock design / Owner decision pack | OPEN / NOT MERGED; latest audit disposition INCONCLUSIVE; mergeable=false at last check | DO NOT MERGE. Resolve exact-Head CI/audit and residual governance gates; retain PR-specific findings. |
| #9 | GitHub Linguist MQL5 classification | OPEN / NOT MERGED; head `f03550db41cc98ee2768c178d1a0076383e78c126b93c4209216688d4fb6ecf9`; exact-Head PR CI run #460 SUCCESS | Recheck against the current base after PR #10 merge; bot comments are not human approvals, and no human approval is required solely under GOV-01 Revised. |
| #10 | GOV-01 Revised — Owner-Led Review Policy | CLOSED / MERGED | Incorporated in merge commit `1c210dcbc0613b675a144d70f3c09fd5fd38e55797ae1792bac946ff7f720fb2`. |

PR status and CI are volatile. At every new session, fetch the live PR, exact Base/Head SHA, complete changed-file list, and exact-Head CI before acting. This table is a dated checkpoint, not a substitute for live verification.

### 9.3 Workflow rules now in force

1. **Build Chat:** implementation, tests, PR coordination, and repository-wide documentation synchronization.
2. **Audit Chat:** exact-SHA technical audit; may publish append-only audit-report documentation only. It remains prohibited from changing source, strategy, parameters, ADR/spec/governance decisions, branches, PR state, or merge status.
3. **Project Owner:** sole authority for strategy decisions, risk acceptance, final PR acceptance, and explicit merge authorization.
4. Do not equate CI success or GitHub's "Ready to merge" status with Owner acceptance.
5. Do not equate CI/static checks with MetaEditor compilation, MT5 runtime, Strategy Tester, forward/demo validation, or strategy correctness.
6. Preserve all historical audit reports and evidence under `docs/audit/**` as append-only.

### 9.4 Required startup protocol

1. Read this checkpoint and the controlling [Owner-Led Review Policy](owner-led-review-policy.md).
2. Fetch live status and exact Base/Head SHA for all active PRs, currently #8 and #9.
3. Inspect complete changed-file lists/diffs and applicable exact-Head CI.
4. Check current audit report/disposition for the exact HEAD; re-audit material changes.
5. Treat GitHub administrative branch protection as UNVERIFIED until directly inspected.
6. State Engineering Foundation Status and Trading Strategy Implementation Status separately.
7. Do not merge or change strategy without explicit Project Owner authorization.

**Checkpoint update record:** PR #10 merge and current PR register recorded 2026-12-26. This continuity file is living governance documentation; historical audit/evidence files remain immutable.


## 10. Timezone dataset and Trusted UTC policy continuity — DG-O01 through DG-O15 (2026-12-26)

**This section records the timezone-data and trusted-UTC policy workstream.** It supplements the governance/PR continuity above and does not replace PR-specific exact-SHA verification.

### 10.1 Canonical specification location and verified revision

- Specification: `goldscalper-ea/docs/coding/timezone-dataset-generator-spec-v1.md`.
- Working branch: `docs/implementation-traceability-v1`.
- Latest verified DG-O15 specification commit: `992c34044724aab0b64b3e265250a305ee1bdc9663c67bcc9642289434c88467`.
- Latest verified specification blob SHA: `d95c48035737f752c0aacf67add671550ea77d460596525f67bf8d06a66a43dd`.
- DG-O15 formal decision record is in Section 28.11; decision matrix records DG-O15 as OWNER-APPROVED.
- The exact commit was fetched and the DG-O15 section, formal approval, decision matrix row, and implementation boundary were verified against that commit. DG-O14 remains recorded in Section 27.16.

### 10.2 Approved policy baseline

The following Owner decisions are recorded as approved in the timezone specification:

- DG-O01 through DG-O07: toolchain, tzdb source, inventory/coverage, transition format, manifest, and signature policy.
- DG-O08 through DG-O13: dataset versioning/layout, repository and CI layout, fixture corpus, validity/revocation dimensions, immutable runtime package, and logical MQL5 loader contract.
- **DG-O14 — Trusted UTC Provider Contract: APPROVED — entire recommendation.**
  - Decision date: 2026-12-26.
  - Owner note: **Tidak ada.**
  - Trusted UTC must be independently evidenced; host wall-clock and broker server time are not automatically trusted UTC.
  - Provider identity, source/trust-policy identity, immutable snapshot, precision, uncertainty, freshness, monotonic continuity, source conflict, and conservative boundary handling are mandatory contract dimensions.
  - Trusted UTC validity remains separate from dataset integrity/identity/coverage, Broker Profile validity, operational/revocation state, and schedule validity.
  - Unknown, stale, uncertain, conflicting, discontinuous, unauthenticated, or unavailable UTC evidence blocks dependent new exposure decisions and affected pending fills. Existing-position handling remains governed by F-01/F-02/G-21.
  - Numeric freshness, uncertainty, drift, source-disagreement, and offline-age thresholds remain OPEN; they must be evidence-based and separately specified before implementation.

### 10.3 Implementation boundary — still in force

DG-O01 through DG-O14 approvals establish policy/interface requirements only. They do NOT authorize:
- timezone dataset generation, signing, release publication, installation, activation, or rollback;
- selection/deployment of a production Trusted UTC provider or time authority;
- NTP/PTP/HTTPS/API/network transport or trust/revocation transport;
- DLL, executable, shell process, external service, or new runtime dependency;
- timezone loader, Ed25519 verifier, Trusted UTC provider source, or trading integration implementation;
- production Broker Profile values/mappings/schedules or Strategy Tester fixture/baseline changes;
- changes to strategy, parameters, parameter hash, CSV schema, EA source, or PR #8.

Any excluded implementation or deployment requires a separate technical/security design and explicit Owner authorization. DG-O14 does not modify DG-O01–DG-O13, F-01, F-02, G-02, G-06, or G-21.

### 10.4 Separate project status reporting

**Engineering Foundation Status**
- Governance/policy: DG-O01–DG-O16 approved as recorded in the timezone specification.
- Timezone generator, package loader, signature verifier, and Trusted UTC provider: policy/interface design only; implementation not authorized and not accepted.
- Do not represent the timezone workstream as implemented, runtime-tested, or broker-ready.

**Trading Strategy Implementation Status**
- Remains **INCOMPLETE / SKELETON** per the Project Owner confirmation recorded earlier in this checkpoint.
- No DG-O14 decision completes or substitutes for strategy specification, implementation, risk controls, Strategy Tester validation, or forward/demo validation.

### 10.5 Next-session continuity and next proposed work

1. Read this checkpoint, then fetch the current timezone specification branch and exact latest commit/blob before continuing.
2. Confirm DG-O14 remains present and OWNER-APPROVED; do not assume the recorded branch head remains current.
3. Preserve all implementation boundaries and OPEN numeric thresholds.
4. DG-O15 is approved and recorded in Section 10.6 and in Section 28 of the canonical timezone specification. No production provider or transport has been selected. DG-O16 has not yet been approved; its scope is the next proposed Owner decision.
5. Continue reporting Engineering Foundation Status and Trading Strategy Implementation Status separately.

**Checkpoint update record:** DG-O14 approval and its verified specification commit/blob recorded on 2026-12-26. This checkpoint remains living continuity documentation; immutable audit/evidence files must not be rewritten.


### 10.6 DG-O15 Owner approval and verified specification state — 2026-12-26

- **Decision:** DG-O15 — Trusted UTC Source and Provider Architecture — **APPROVED, entire recommendation**.
- **Owner note:** Tidak ada.
- **Canonical specification:** `goldscalper-ea/docs/coding/timezone-dataset-generator-spec-v1.md`, branch `docs/implementation-traceability-v1`.
- **Verified commit:** `992c34044724aab0b64b3e265250a305ee1bdc9663c67bcc9642289434c88467`.
- **Verified file blob SHA:** `d95c48035737f752c0aacf67add671550ea77d460596525f67bf8d06a66a43dd`.
- **Formal record:** Section 28.11; decision matrix row DG-O15 = OWNER-APPROVED. Exact commit/file content were fetched and checked after the update.
- **Approved architecture direction:** Trusted UTC Authority → replaceable Provider Adapter → Trusted UTC Validation Engine → immutable Trusted UTC Snapshot → GoldScalper Time Context → Trading Gate. Dataset loader and Broker Profile remain separately validated inputs to Time Context.
- **Provider candidates A/B/C are architecture candidates only.** No production provider, authority, transport, or service has been selected. Broker server time is not promoted to primary Trusted UTC.
- **Monotonic time is bounded continuity from a validated snapshot, not an unlimited fallback.** Provider selection/failover remains explicit; no implicit source voting, averaging, or substitution.
- **Broker-agnostic rule:** broker/server timestamp conventions and timezone mapping remain explicit Broker Profile concerns. Exness remains a sample development/test environment only.
- **Implementation boundary:** DG-O15 does not authorize provider/transport selection or deployment, NTP/PTP/HTTPS/API/IPC activation, local sidecar/service, DLL/executable/shell/new runtime dependency, source-code/MQL5 implementation, trading integration, Profile or Strategy Tester changes, dataset release/activation, or broker deployment. DG-O01–DG-O14 remain unchanged.
- **Next work:** DG-O16 has been approved and recorded in Section 10.7. No DG-O17 proposal has been approved or scoped; await a separately framed Owner decision before proceeding.

**Checkpoint update record:** DG-O15 approval and exact verified specification commit/blob recorded on 2026-12-26. This checkpoint remains living continuity documentation; immutable audit/evidence files must not be rewritten.


### 10.7 DG-O16 Owner approval and verified specification state — 2026-12-26

- **Decision:** DG-O16 — Trusted UTC Quantitative Validity Thresholds and Measurement Protocol — **APPROVED, entire recommendation**.
- **Owner note:** Tidak ada.
- **Canonical specification:** `goldscalper-ea/docs/coding/timezone-dataset-generator-spec-v1.md`, branch `docs/implementation-traceability-v1`.
- **Verified commit:** `75b2d6fa48881f1cc65f795ac3851dc72520e35e29df1c35b41065ac915eedd0`.
- **Verified file blob SHA:** `160e1a8d0664684c8d96017e35e793af3c13285b50074c0729fa22256759edad`.
- **Formal record:** Section 29.11; decision matrix row DG-O16 = OWNER-APPROVED. Exact commit/file content were fetched and checked after the update.
- **Approved threshold dimensions:** maximum sample age, maximum UTC uncertainty, maximum source disagreement where multi-source use is explicitly approved, maximum holdover drift, maximum offline age, and monotonic-clock continuity constraints.
- **Measurement rules:** sample age uses validated monotonic elapsed time; uncertainty uses a conservative, evidenced budget; holdover is bounded continuity from a previously validated snapshot; source disagreement does not authorize majority voting, averaging, nearest-host-clock selection, or implicit failover.
- **Status behavior:** UTC_VALID requires every required measurement and threshold to be present, supported, and within approved limits. Missing evidence or threshold cannot produce UTC_VALID. Stale, uncertain, conflict, discontinuity, unknown, unauthenticated, and unavailable states remain distinct.
- **Numeric values:** DG-O16 intentionally assigns no speculative numeric thresholds. Each future value requires provider/platform measurements, uncertainty/drift evidence, risk analysis, versioned policy, boundary tests, and explicit Owner approval.
- **Implementation boundary:** DG-O16 does not authorize numeric threshold activation, provider/transport selection, provider or monotonic-clock implementation, new runtime dependencies, MQL5/trading integration, Profile or Strategy Tester changes, dataset release/activation, or broker deployment. DG-O01–DG-O15 remain unchanged.
- **Next work:** no DG-O17 proposal has been approved or scoped. Await a separately framed Owner decision before proceeding.

**Checkpoint update record:** DG-O16 approval and exact verified specification commit/blob recorded on 2026-12-26. This checkpoint remains living continuity documentation; immutable audit/evidence files must not be rewritten.


### 10.8 DG-O17 Owner approval and verified specification state — 2026-12-26

- **Decision:** DG-O17 — Monotonic Clock Source, Identity and Continuity Contract — **APPROVED, entire recommendation**.
- **Owner note:** “Apakah perlu sedetail ini untuk pengukuran waktu?” The approved contract retains sufficient design detail for measurable lifecycle/continuity guarantees while preferring the simplest implementation that demonstrably satisfies the contract.
- **Canonical specification:** `goldscalper-ea/docs/coding/timezone-dataset-generator-spec-v1.md`, branch `docs/implementation-traceability-v1`.
- **Formal record:** Section 30.11; decision matrix row DG-O17 = OWNER-APPROVED.
- **Approved direction:** provider-agnostic monotonic-clock adapter; explicit source and epoch identity; lifecycle-aware continuity; detection/rejection of rollback, reset, stall, wrap/overflow, and unsupported resolution; no wall-clock or broker-time fallback.
- **Source selection:** OS monotonic clock, MT5 runtime counter, and dedicated local service remain candidates only. No production source is selected. Prefer the simplest source/adapter that passes target-platform evidence; do not introduce a dedicated service without demonstrated need.
- **Integration:** DG-O16 age/offline/holdover calculations may use only readings accepted by the DG-O17 continuity contract. Numeric thresholds remain separately OPEN under DG-O16.
- **Implementation boundary:** DG-O17 does not authorize source selection/deployment, local service/DLL/executable/IPC/network transport/new dependency, MQL5/source implementation, Trusted UTC provider changes, numeric thresholds, Profile/Strategy Tester changes, dataset release/activation, strategy/parameter/CSV/EA source changes, or PR #8.
- **Next work:** any implementation/source selection or numeric tolerance proposal requires target-platform evidence and a separate explicit Owner authorization. DG-O01–DG-O17 are policy approvals only; no implementation authorization is implied.


### 10.9 DG-O18 Owner approval and verified specification state — 2026-12-26

- **Decision:** DG-O18 — Pinned TZif Compilation and Extraction Pipeline — **APPROVED, Candidate A; entire recommendation**.
- **Owner statement:** “Ya setuju kandidat A, Saya setuju rekomendasi DG-018”
- **Selected method:** compile the exact pinned IANA tzdb 2026f source using a separately pinned build-time `zic` compiler; parse and validate its TZif output with a narrowly scoped Python standard-library parser; normalize the validated transitions into the existing DG-O05 canonical CSV and DG-O06 Manifest.
- **Canonical specification:** `goldscalper-ea/docs/coding/timezone-dataset-generator-spec-v1.md`, branch `docs/implementation-traceability-v1`.
- **Verified specification commit:** `8c9cb78cc60a1a2e8cf67ff582774099cb644f4a61f71c3583ba05484d54e627`.
- **Verified specification blob SHA:** `346393e269f07aef2c9e2fb5de0f6f016850c5dbede1862442d46bdefc9b9e68`.
- **Formal record:** Section 31.9; decision matrix row DG-O18 = OWNER-APPROVED. The exact commit was fetched after update and the Section 31 heading, formal Owner decision, and decision-matrix row were verified.
- **Pipeline:** pinned IANA tzdb 2026f → pinned build-time `zic` compiler → TZif output → Python TZif parser → transition normalization/validation → canonical CSV + Manifest.
- **Mandatory controls:** compiler provenance and binary digest; full DG-O04 coverage through 2051-01-01 exclusive; future recurring-rule expansion; explicit Zone/Link alias integrity; TZif structural and semantic validation; independent golden/reference tests; deterministic canonical output; fail-closed behavior.
- **Unselected details:** exact `zic` flags, toolchain version, build commands, parser implementation, and executable digest remain to be established by evidence and implementation planning. No arbitrary host/system `zic` or host timezone data may be used.
- **Implementation boundary:** DG-O18 approves the method and validation requirements only. It does not authorize Python generator/parser implementation, production compiler deployment, dataset generation/signing/release/activation, changes to DG-O04/DG-O05/DG-O06/DG-O07 or dataset baseline, MQL5 loader/verifier/Trusted UTC implementation, Strategy Tester production changes, strategy/parameter/EA source changes, or PR #8.
- **Engineering Foundation Status:** DG-O01–DG-O18 are policy/design approvals. Generator, TZif parser, package loader, signature verifier, Trusted UTC provider, and monotonic-clock implementation remain NOT IMPLEMENTED / NOT ACCEPTED.
- **Trading Strategy Implementation Status:** remains **INCOMPLETE / SKELETON**. DG-O18 does not specify, implement, or validate trading strategy behavior.
- **Next step:** prepare a separately scoped evidence/prototype plan for the pinned `zic` build and TZif extraction method. Do not begin implementation or release work without the applicable explicit Owner authorization.

**Checkpoint update record:** DG-O18 approval and exact verified specification commit/blob recorded on 2026-12-26. This checkpoint remains living continuity documentation; immutable audit/evidence files must not be rewritten.


### 10.10 DG-O23 Owner approval and verified specification state — 2026-12-26

- **Decision:** DG-O23 — Exact Toolchain Version and Compatibility Matrix — **APPROVED, Candidate A; entire recommendation**.
- **Owner statement:** “Setuju seluruh rekomendasi DG-O23 — Candidate A.”
- **Owner note:** “Tidak ada.”
- **Canonical specification:** `goldscalper-ea/docs/coding/timezone-dataset-generator-spec-v1.md`, branch `docs/implementation-traceability-v1`.
- **Verified specification commit:** `242a65e6d3a935568aecf54ff65fd34f20657134bc9b288dc0df8a8e07ccc844`.
- **Verified specification blob SHA:** `81468741ca5f0efe06dbecada5d9df2ad1f30ca8c02c2de64c3a8ada52f38928`.
- **Formal record:** Section 36.8; decision matrix row DG-O23 = OWNER-APPROVED. The updated specification was fetched after the write and the approval record was verified.
- **Approved candidate baseline:** Debian 13.8 (Trixie) minimal official OCI image candidate; native Linux `amd64`/x86_64 GNU target; GCC `14.2.0-19`; Binutils `2.44-3`; GNU Make `4.4.1-2`; and `libc6-dev` `2.41-12+deb13u6`.
- **Outstanding evidence:** immutable OCI image/index and platform-specific digest; immutable Debian package snapshot and signed metadata identity; direct/transitive package versions, architectures and digests; complete dependency closure; container engine/runtime version; exact build commands/flags; actual tzcode 2026f compilation, functional qualification, and DG-O19 P1 repeatability. These remain NOT VERIFIED.
- **Approval boundary:** candidate-baseline selection only. DG-O23 does not authorize OCI/package acquisition, trust-anchor/key selection, provisioning, installation, toolchain execution, `zic` build, Build A/Build B execution, build-script/CI/generator/parser implementation, dataset release, runtime integration, or EA/strategy changes. Each such activity requires a separately scoped explicit Owner authorization.
- **Engineering Foundation Status:** DG-O01–DG-O23 policy/design decisions are approved to their stated scope; toolchain acquisition/provisioning/build, generator, TZif parser, package loader, signature verifier, Trusted UTC provider, and monotonic-clock implementation remain NOT IMPLEMENTED / NOT ACCEPTED.
- **Trading Strategy Implementation Status:** remains **INCOMPLETE / SKELETON**. DG-O23 does not specify, implement, or validate trading strategy behavior.
- **Next step:** prepare a separately scoped evidence plan for immutable OCI/package identity and complete dependency closure before any authorized acquisition or build activity.

**Checkpoint update record:** DG-O23 approval and exact verified specification commit/blob recorded on 2026-12-26. Immutable audit/evidence files remain append-only.

### 10.11 DG-O24 Owner approval and verified specification state — 2026-12-26

- **Decision:** DG-O24 — Immutable OCI Image, Debian Package Snapshot and Dependency-Closure Evidence Plan — **APPROVED, entire recommendation**.
- **Owner statement:** “Setuju seluruh rekomendasi DG-O24.”
- **Owner note:** “Tidak ada.”
- **Canonical specification:** `goldscalper-ea/docs/coding/timezone-dataset-generator-spec-v1.md`, branch `docs/implementation-traceability-v1`.
- **Verified specification commit:** `d53b153ad0b16d86490e22b987e1e3a686289cb38a11e9f9c048daa17a4971b7`.
- **Verified specification blob SHA:** `b175271277ae46b407dad4f7e1a173f543028d6fff295b925a8e75c7c5b171d1`.
- **Formal record:** Section 37.8; decision matrix row DG-O24 = OWNER-APPROVED. The updated specification was fetched after the write and the approval record was verified.
- **Approved scope:** complete DG24-G01 through DG24-G12 evidence plan: OCI publisher/reference/index and `linux/amd64` manifest identity; Debian immutable snapshot and archive metadata signature trust; signed Release-to-Packages index integrity; complete direct/transitive package closure; per-package identity, architecture, byte length and SHA-256; trust-domain separation; immutable evidence bundle; and fail-closed failure/change handling.
- **Outstanding execution:** no OCI registry or Debian repository access, metadata/artifact download, key/keyring import or trust, package resolution/acquisition, provisioning, installation, container/toolchain execution, `zic` build, or Build A/Build B is authorized by DG-O24. All DG24 gates remain NOT VERIFIED until execution artifacts exist under a separate explicit Owner authorization.
- **Engineering Foundation Status:** DG-O01–DG-O24 policy/design decisions are approved to their stated scope; OCI/package evidence acquisition, toolchain provisioning/build, generator, TZif parser, package loader, signature verifier, Trusted UTC provider and monotonic-clock implementation remain NOT IMPLEMENTED / NOT ACCEPTED.
- **Trading Strategy Implementation Status:** remains **INCOMPLETE / SKELETON**. DG-O24 does not specify, implement, or validate trading strategy behavior.
- **Next step:** prepare a separately scoped request for the exact evidence-execution activity and its permitted boundaries; do not access registries/repositories or acquire artifacts without that authorization.

**Checkpoint update record:** DG-O24 approval and exact verified specification commit/blob recorded on 2026-12-26. Immutable audit/evidence files remain append-only.


### 10.12 DG-O25 Owner approval and verified specification state — 2026-12-26

- **Decision:** DG-O25 — Evidence Execution Authorization and Acquisition Procedure — **OWNER-APPROVED, entire recommendation**.
- **Owner statement:** “Setuju seluruh rekomendasi DG-O25.”
- **Owner note:** “Tidak ada.”
- **Canonical specification:** `goldscalper-ea/docs/coding/timezone-dataset-generator-spec-v1.md`, branch `docs/implementation-traceability-v1`.
- **Formal record:** Section 38.10; Decision Matrix row DG-O25 = OWNER-APPROVED.
- **Approved scope:** staged governance procedure separating DG-O25 procedure approval from a separate, explicit, complete, bounded Evidence Run Authorization (ERA) for each evidence run. Each ERA must identify exact OCI and Debian targets, platform/snapshot/components, trust preconditions, permitted retrieval/resolution/download/verification operations, execution environment, evidence destination/retention, time boundary, expected outputs and stop conditions.
- **Trust boundary:** an ordinary ERA may use only an already approved Debian archive trust configuration. Retrieval of public trust material does not make it trusted. Importing/accepting/deploying a new trust anchor requires a separate Owner decision and trust-bootstrap procedure. Debian archive trust remains separate from IANA OpenPGP and DG-O07 Ed25519 trust.
- **Permitted activity:** only operations explicitly allowlisted in an approved ERA, potentially including bounded OCI metadata/image-byte retrieval, Debian snapshot metadata/index retrieval, dependency resolution against one immutable snapshot, optional `.deb`/OCI layer acquisition, local digest/signature/index verification, evidence packaging and gate reporting.
- **Prohibited under DG-O25:** package/image installation or provisioning; package unpack/configuration; container execution; compiler/toolchain/`zic` execution; Build A/Build B; build/acquisition automation, CI, generator/parser/runtime implementation; dataset release; runtime integration; EA/strategy/parameter/CSV/PR #8 changes.
- **Stop conditions:** scope mismatch, unapproved redirects/fallback repositories, unexpected OCI digest/platform, unavailable/incoherent snapshot, signature/index/package integrity failure, incomplete dependency closure, trust ambiguity, evidence-custody failure, or attempted prohibited operation.
- **Current authorization state:** DG-O25 approval does **not** create an ERA. No ERA has been issued. No registry/repository access, key/trust action, metadata/artifact download, package resolution/acquisition, verification execution, provisioning, installation, container/toolchain execution, `zic` build, or Build A/Build B is authorized at this point.
- **Engineering Foundation Status:** DG-O01–DG-O25 are approved to their recorded policy/design scope. OCI/package evidence acquisition and verification remain unexecuted pending a separate ERA. Toolchain provisioning/build, generator, TZif parser, loader, verifier and Trusted UTC implementation remain NOT IMPLEMENTED / NOT ACCEPTED.
- **Trading Strategy Implementation Status:** remains **INCOMPLETE / SKELETON**. DG-O25 does not specify, implement, or validate trading strategy behavior.
- **Next step:** prepare a separate, exact-scope ERA for Project Owner review. Do not begin any acquisition or verification activity until that ERA is explicitly approved.

**Checkpoint update record:** DG-O25 Owner approval and its no-implicit-authorization boundary recorded on 2026-12-26. Immutable audit/evidence files remain append-only.

### 10.13 DG-O26A Debian archive trust bootstrap policy — OWNER-APPROVED, Candidate A — 2026-12-27

- **Decision ID:** DG-O26A — Debian Archive Trust Bootstrap Policy.
- **Decision:** **OWNER-APPROVED — Candidate A** (2026-12-27).
- **Owner statement:** “Setuju rekomendasi DG-O26A — Candidate A.”
- **Owner note:** Not provided.
- **Canonical specification:** `goldscalper-ea/docs/coding/timezone-dataset-generator-spec-v1.md`, branch `docs/implementation-traceability-v1`.
- **Verified specification commit:** `1af2b41ce93a15c62028a48f9c3caeef0b9d10f65768b8e94bb653ecca67b871`.
- **Verified specification blob SHA:** `b93ad0bb2e1de247d461140bbbbf508e9938df29ab0821cc7534a3d15793bc7a`.
- **Formal record:** Section 39.11; decision matrix row DG-O26A = OWNER-APPROVED — Candidate A.
- **Approved scope:** adopt the complete policy in Sections 39.1–39.10: independently corroborated full-fingerprint pinning through at least two demonstrably independent channels; explicit Owner acceptance of exact fingerprint(s) and Debian archive role; dedicated project-scoped verification keyring; no ambient/global trust fallback; fail-closed key lifecycle and repository-signature verification.
- **Owner-confirmed prerequisite:** the intended Windows acquisition environment does not currently have an already approved Debian archive trust configuration. Project state remains TRUST NOT ESTABLISHED.
- **Current trust state:** no accepted Debian archive fingerprint; no dedicated project keyring; Debian repository signature verification not authorized or executed.
- **Governance sequence:** policy approval does not authorize external access. Candidate fingerprint evidence retrieval requires a separate exact-scope authorization. Trust-anchor acceptance requires a separate explicit Owner decision identifying exact fingerprint(s), role and evidence revision. Keyring creation and signature verification require their own scoped authorization.
- **Explicit boundary:** DG-O26A approval does NOT authorize Debian/OCI access, key-material retrieval, fingerprint acceptance, key import, keyring creation, repository signature verification, package resolution/acquisition, ERA-01, provisioning, installation, container/toolchain execution, `zic` build, Build A/Build B, implementation, dataset release, runtime integration, or EA/strategy changes.
- **Engineering Foundation Status:** DG-O01–DG-O25 remain approved to their recorded policy scope; DG-O26A policy is approved. Debian archive trust anchor is not yet established; trust-material retrieval and all OCI/Debian evidence acquisition remain unexecuted. Toolchain provisioning/build and generator/runtime implementation remain NOT IMPLEMENTED / NOT ACCEPTED.
- **Trading Strategy Implementation Status:** remains **INCOMPLETE / SKELETON**.

**Checkpoint update record:** DG-O26A Candidate A policy approval and its no-implicit-authorization boundary recorded on 2026-12-27. No trust-material retrieval, key acceptance/import, keyring creation, repository signature verification, or evidence execution is authorized by this checkpoint entry.

### 10.14 DG-O26B Debian trust fingerprint evidence acquisition authorization — OWNER-APPROVED — bounded evidence acquisition only — 2026-12-27

- **Decision ID:** DG-O26B.
- **Owner statement:** “Baik setuju gunakan DG-O26B — Debian Trust Fingerprint Evidence Acquisition Authorization.”
- **Canonical specification:** `goldscalper-ea/docs/coding/timezone-dataset-generator-spec-v1.md`, branch `docs/implementation-traceability-v1`.
- **Verified specification commit:** `2a3e4c6804e6aefbf7ef64b34d57d261de01527c83411e5ca3b74a298c7b372e`.
- **Verified specification blob SHA:** `48816ea60045ad69a840196041aed7277130c43f5b4440ef403b24cdcd650ce1`.
- **Formal record:** Section 40.7; Decision Matrix row DG-O26B = OWNER-APPROVED — bounded evidence acquisition only.
- **Approved scope:** exact allowlisted public sources and bounded retrieval/inspection of Debian 13/Trixie archive automatic, security archive automatic, and stable release key candidate material; record raw bytes, full primary/subkey fingerprints, role, validity/revocation, provenance, source independence, retrieval metadata and SHA-256 evidence.
- **Source-independence control:** Debian-hosted publication endpoints are not two independent administrative trust channels. Third-party sources are corroboration candidates only; independence must be demonstrated. If two genuinely independent channels cannot be established, mark NOT VERIFIED and stop; do not weaken DG-O26A.
- **Explicit boundary:** no fingerprint accepted; no key import/trust, keyring creation, trust-store modification, Debian repository signature verification, ERA-01, OCI/Debian repository metadata/package access, dependency resolution/acquisition, provisioning, installation, container/toolchain execution, `zic` build, Build A/Build B, implementation, dataset release, runtime integration, or EA/strategy changes.
- **Current trust state:** **TRUST NOT ESTABLISHED**. Accepted Debian archive fingerprints: NONE. Dedicated project keyring: NOT CREATED. Repository signature verification: NOT AUTHORIZED / NOT EXECUTED.
- **Next stage:** execute only the DG-O26B allowlisted evidence retrieval/inspection, preserve immutable raw evidence, then submit the evidence package for a separate Project Owner fingerprint-acceptance decision. Keyring creation and signature verification remain separate later authorizations.

**Checkpoint update record:** DG-O26B bounded evidence-acquisition authorization and its exact scope/no-implicit-trust boundary recorded on 2026-12-27. No key has been accepted or imported and no repository signature has been verified.
### 10.15 DG-O26B initial evidence retrieval attempt — STOPPED / NOT VERIFIED — 2026-12-27

- The exact allowlisted public certificate URL `https://ftp-master.debian.org/keys/archive-key-13.asc` was attempted after DG-O26B approval.
- Retrieval failed before any response body or certificate bytes were available. No HTTP status, redirect chain, byte length, or SHA-256 was obtained; no raw key artifact was retained.
- The DG-O26B mandatory stop condition for an unavailable allowlisted artifact was applied. No retry, alternate tool, alternate URL, or mirror substitution was attempted.
- **Current disposition:** attempted artifact NOT VERIFIED; trust remains **TRUST NOT ESTABLISHED**. No key was accepted/imported, no project keyring was created, and no Debian repository signature was verified.
- Canonical specification execution note: Section 40.8, branch `docs/implementation-traceability-v1`, update commit recorded below.
- **Specification update commit:** `b2ef62556a058d9ce267ae4a0af8b8d29e703d6aa34ac2505372b98d3c8a0945`.
- **Specification blob SHA:** `9ac22a3acddf2c34159353cada2aefe76af1611c8034ad80557e21a9d50b4e20`.
- **Next action:** pause and request Project Owner disposition before any retry or source/tool change.
### 10.16 DG-O26B-R1 same-URL alternate retrieval authorization — OWNER-APPROVED — 2026-12-27

- **Owner statement:** “Setuju DG-O26B-R1 — same URL, alternate retrieval method.”
- **Scope:** one narrowly scoped retry for `https://ftp-master.debian.org/keys/archive-key-13.asc` only, using the web retrieval/open capability instead of the previously failed download method.
- **Canonical procedure:** Section 40.9 of `goldscalper-ea/docs/coding/timezone-dataset-generator-spec-v1.md`, branch `docs/implementation-traceability-v1`.
- **Specification authorization commit:** `85f3c4a2ed40e2bb484bb8ee13730a3d2d3d978506e7e9d6d496a093bc87d319`.
- **Specification blob SHA:** `82dc04cfb4758b25b9cdf33a41b874152fcd4d8999de389313d0a8858083cf0e`.
- No URL/host/source/key-role change is authorized. No redirect to another target, other Debian/third-party source, mirror, keyserver, repository metadata, OCI resource or package retrieval is authorized.
- If exact certificate bytes and required retrieval metadata cannot be preserved, mark NOT VERIFIED and stop; do not reconstruct bytes from rendered text.
- No key import/acceptance/trust, keyring creation, trust-store modification, Debian repository signature verification, ERA-01, metadata/package access, dependency resolution/acquisition, provisioning, installation, container/toolchain execution, `zic` build, Build A/Build B, implementation, dataset release, runtime integration, or EA/strategy changes.
- **Trust status:** TRUST NOT ESTABLISHED; no fingerprint accepted; no keyring; no repository signature verification.
### 10.17 DG-O26B-R1 execution result — STOPPED / NOT VERIFIED — 2026-12-27

- The authorized alternate web retrieval/open method was attempted against the exact same URL `https://ftp-master.debian.org/keys/archive-key-13.asc`.
- The retrieval capability reported that the URL was not accessible. No response body, HTTP status/headers, redirect chain or raw certificate bytes were returned. No certificate byte length or SHA-256 is available. Retrieval error reference: `turn788356view0`.
- DG-O26B-R1 is exhausted. The attempt is **NOT VERIFIED**. No third method, alternate URL, host, mirror, keyserver or source was attempted.
- Specification execution result: Section 40.10; update commit `db513feb65f551b9f3a4ec4e41d4ece7492d2ff0fa2ad819879e449bd46d14aa`; blob SHA `dd52563970e2e4d190b21508e080ca9fe7216dd13d802c4875cbe0d97936ec93`.
- **Current trust state:** TRUST NOT ESTABLISHED. No fingerprint accepted, no key imported, no keyring created, no Debian repository signature verified.
- **Next step:** await a new explicit Project Owner disposition before any further retrieval or source/method change.


## 12. Owner-approved local-first development direction — 2026-12-28

**This is the current execution-priority overlay.** It takes precedence over earlier broad infrastructure sequencing for the initial development stage, but it does not amend ADR-002, revoke approved strategy/architecture decisions, alter locked parameter/hash/CSV contracts, or authorize implementation by itself.

### 12.1 Owner direction and resource constraint

The Project Owner confirmed that available resources are limited and the initial objective must avoid requiring a dedicated server, Debian environment, OCI infrastructure, or other costly external infrastructure.

The immediate project objective is:

**Make GoldScalper EA runnable in the locally available Windows/MetaEditor/MT5 environment, verify real CSV output, and use local CSV analysis to prepare and test parameter-set candidates.**

Use existing local resources:
- Windows PC and MetaEditor/MT5 terminal/Strategy Tester.
- Existing Git repository and approved local integration scripts.
- Existing Python environment and CSV tooling.
- Existing G0 CSV schema 1.1 and GS-PARAM-HASH-V2 contract.

### 12.2 Simplified execution sequence

1. **Read-only baseline audit:** verify exact branch/HEAD, source implementation state, parameter contract/inventory, CSV writer/schema, available tests, MT5 integration target, and current CI/audit evidence.
2. **Minimum runnable EA:** prepare a bounded implementation plan to compile and run only the behavior already specified/approved. Do not invent strategy rules or defaults to fill missing skeleton code.
3. **Local Strategy Tester smoke test:** verify initialization, test execution, logs, and actual CSV outputs. Label this as smoke-test evidence; it does not establish strategy completeness, profitability, or live readiness.
4. **CSV integrity:** validate actual output against existing schema 1.1 and parameter identity. No schema/hash change is implied.
5. **Local offline analysis:** use Python to inspect/compare CSV runs and prepare provisional `.set` candidates only within the currently authorized parameter space.
6. **Candidate retest:** rerun candidates in MT5 Strategy Tester and preserve source identity, exact input/preset, data interval, tester model/settings, and result provenance.
7. **Later statistical/operational validation:** walk-forward, untouched holdout, stress, and forward/demo requirements remain governed by ADR-002 and the applicable evaluation protocol. Exploratory optimization is not final candidate acceptance.

### 12.3 Mandatory Owner approval through chat for every change

The Project Owner requires an explicit chat approval **before every bounded repository change package**, including source changes, bug fixes, refactoring, tests, scripts, parameter/preset/hash/CSV changes, and documentation.

Before implementation, Build Chat must present:
- problem and intended result;
- exact proposed scope and affected files/components;
- implementation approach and material alternatives;
- strategy/risk/compatibility/data implications;
- tests and evidence planned;
- explicit exclusions.

Approval is limited to the stated scope. If new findings require scope expansion or a materially different approach, stop and request new Owner approval. No implementation is authorized by silence, inferred consent, or an approval given for another scope. ODP is not required for every routine change; use a concise chat change proposal for routine work and reserve formal ODP for material Owner decisions.

Implementation approval does not authorize merge, release, or deployment. Those remain separate Owner decisions.

### 12.4 Deferred infrastructure — not cancelled

The following workstreams are deferred from the initial local-first objective:
- Debian trust bootstrap, fingerprint evidence acquisition/acceptance, and keyring work;
- OCI/package acquisition and controlled Debian toolchain provisioning;
- timezone dataset generator, TZif compilation, and production loader;
- production Trusted UTC provider/transport and monotonic-clock implementation;
- dedicated server, hosted automation, and deployment infrastructure.

All previously approved DG-O01 through DG-O26B decisions and B1 strategy/account/time policy remain recorded and binding to their approved scope. Deferral is scheduling/prioritization only; it does not revoke approvals, alter normative requirements, or authorize a shortcut.

Do not replace required trusted UTC/timezone/session evidence with broker server time, fixed hours, hard-coded schedules, or unvalidated assumptions. If a required test or implementation path is blocked by a deferred dependency, record the exact blocker and request a narrowly scoped Owner decision before proceeding.

DG-O26B remains **PAUSED** following the exhausted DG-O26B-R1 retrieval attempt. Trust remains **NOT ESTABLISHED**; no fingerprint is accepted, no dedicated keyring exists, no repository signature verification is authorized/executed, and no ERA-01 is issued. This local-first priority does not resume DG-O26B/R2 or authorize further retrieval.

### 12.5 Reporting and current workstream status

Every project update must continue to report separately:

**Engineering Foundation Status**
- State actual compile, MT5 integration, CSV, Python, and CI evidence against exact SHA and environment.
- Do not claim a local test passed unless it was actually run and its evidence recorded.

**Trading Strategy Implementation Status**
- Remains **INCOMPLETE / SKELETON** until approved strategy behavior is implemented and validated.
- Identify specified, approved, implemented, tested, still-skeleton, and blocked components separately.
- CSV output or a successful Strategy Tester launch alone does not prove strategy correctness, statistical validity, profitability, or live readiness.

### 12.6 Immediate next action

Perform only the read-only baseline inspection and return a proposed minimum runnable EA plan. Do not edit source, parameters, CSV schema, strategy rules, or infrastructure until the exact bounded change package is explicitly approved by the Project Owner in chat.

**Checkpoint update record:** Owner-approved local-first development priority and mandatory per-change chat approval recorded on 2026-12-28. This overlay changes execution priority and workflow only; historical audit/evidence remains append-only.
