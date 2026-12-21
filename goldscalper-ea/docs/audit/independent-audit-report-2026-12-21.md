# Independent Re-Audit Report — GoldScalper EA

**Audit date:** 2026-12-21  
**Repository:** `yudhaforex88-cmyk/goldscalper-ea`  
**Audited branch:** `build/b0-foundation`  
**Audited source commit:** `4a7973644f07517792137379b44668d134aed8f727ca16214fffce0f79aaaac7`  
**Audit type:** Read-only independent repository re-audit  
**Report status:** Final for the inspected snapshot; findings remain subject to owner disposition and subsequent verification.

> This report records the state of the exact source commit above. It does not change or certify later commits. The report is intentionally committed on a separate audit branch, not on `build/b0-foundation`.

## 1. Executive verdict

**Verdict: NOT READY FOR MERGE — B0 remains PARTIAL.**

The inspected commit has a successful CI run and meaningful progress in documentation reconciliation, repository inventory, and the `.set` reader. However, the evidence does not establish completion of the B0 acceptance contract.

The principal blockers are:

1. Production hash implementation remains the legacy identity format and is not the approved G-22 canonical identity implementation.
2. The current logic identity is a fixed contract string rather than a digest of a versioned source/logic manifest.
3. Provisional constants identity is not yet enforced end-to-end as ineligible for optimization selection and comparative pooling.
4. MQL5 CSV writer lacks complete escaping, operation-result checking, and concurrency/failure validation.
5. Python and MQL5 parity tests do not consume one shared vector source, and the five repository fixtures are not verified as genuine MT5 exports.
6. The exact audited commit has CI evidence, but the MetaEditor evidence in the repository is bound to a different source commit.

Keep PR #3 in Draft and Issue #2 open. Do not infer strategy readiness from B0 foundation checks.

## 2. Scope and method

The audit inspected the repository tree at the exact commit above (96 files), including:

- MQL5 Experts, Include, Scripts, and test source;
- Python tools and tests;
- parameter inventory and `.set` fixtures;
- ADR-002 and A01–A06 amendment records;
- coding contract, dependency manifest, and implementation roadmap;
- audit handoff, remediation register, WP-03, WP-09, WP-11, and evidence files;
- evaluation protocol, dataset manifest, and trial ledger specifications;
- GitHub PR/issue metadata and Actions workflow/job logs.

The audit used source and documentation review plus direct inspection of GitHub Actions evidence. It did not modify source, strategy rules, parameter values, CSV schema, or the audited branch.

### Evidence classification

- **VERIFIED:** directly observed in the inspected source, test, workflow log, or repository record.
- **PARTIAL:** some required behavior or documentation exists, but a material part remains incomplete or unverified.
- **NOT VERIFIED:** required external or reproducible evidence is absent or tied to another source revision.
- **SUPERSEDED:** an earlier finding no longer describes the current state because a later decision or implementation resolved it.
- **OPEN / BLOCKED-OWNER:** requires an explicit owner decision; audit must not invent a default.
- **KNOWN GAP:** current documentation acknowledges the gap, but acknowledgement is not implementation closure.

Severity:
- **High:** affects identity integrity, selection validity, or a required B0 acceptance gate.
- **Medium:** affects telemetry integrity, reproducibility, or architectural enforcement.
- **Low:** documentation/governance follow-up without direct current source behavior impact.

## 3. CI and build evidence

### 3.1 Exact audited commit CI

The inspected GitHub Actions pull-request run is:

- Run: [#50760242615](https://github.com/yudhaforex88-cmyk/goldscalper-ea/actions/runs/50760242615)
- Commit: `4a7973644f07517792137379b44668d134aed8f727ca16214fffce0f79aaaac7`
- Result: **success**

The job log confirms:

| Check | Result |
|---|---|
| Checkout | Exact audited commit |
| Git object format | SHA-256 |
| Python compile check | PASS |
| MQL5 include lint | PASS; 27 MQL5 source files scanned |
| Pytest | **34 passed** |

Push run [#50760236238](https://github.com/yudhaforex88-cmyk/goldscalper-ea/actions/runs/50760236238) also reports success for the same commit.

**Interpretation:** CI is verified for the audited commit. This does not prove MetaEditor compilation, MT5 runtime behavior, live file I/O behavior, or strategy correctness.

### 3.2 MetaEditor evidence boundary

The repository's WP-09 evidence records a compile/parity run against source commit:

`4f8d719eecbdf1c1b4a8e34fed36a33bb5f498b646ee6142a8dc25df10845449`

That evidence records 0 errors and 0 warnings for the EA and parity script, plus five legacy CONST_V1 vectors. It is **not** evidence of a MetaEditor compile of audited commit `4a797364...`.

The MetaEditor/terminal build numbers are also not recorded in the cited evidence. Therefore, do not describe the audited SHA as freshly MetaEditor-compiled.

## 4. Findings

### GS-AUD-001 — Production parameter hash remains legacy and diverges from G-22

- **Severity:** High
- **Status:** VERIFIED / KNOWN GAP
- **Gate:** G3; B0 identity readiness
- **Locations:** `tools/param_hash.py`; MQL5 `Core/Utils.mqh`; `docs/param-hash.md`; ADR-002 §8.4; A05
- **Evidence:** The active legacy payload includes the optimized parameter vector together with `constants_hash`, `ea_version`, and `fractal_version`. The Python implementation formats numeric values to two decimal places. The MQL5 implementation follows the legacy CONST_V1 contract.
- **Normative requirement:** Approved G-22 defines `param_hash` as the canonicalized complete optimization parameter vector only. Constants identity, logic identity, and build/runtime provenance have separate identities. Precision must use fixed per-parameter scaled integers and reject excess precision; numeric scales and comparison tolerance remain OPEN.
- **Impact:** Different parameter values may collapse to the same rounded representation; a patch/version change can also alter parameter identity even when the parameter vector is unchanged. Legacy hashes cannot be treated as the approved G-22 identity for selection or pooling.
- **Required closure:** Owner approves per-parameter scales and comparison tolerance; implement a versioned canonical serializer; separate `param_hash`, `constants_hash`, `logic_hash`, `run_fingerprint`, `compatibility_key`, and `run_key`; reject off-scale values; prove Python/MQL5 parity using the same vectors.
- **Do not:** silently round values or relabel CONST_V1 as G-22 compliant.

### GS-AUD-002 — Logic hash does not yet fingerprint the actual logic source

- **Severity:** High
- **Status:** VERIFIED
- **Gate:** G3; reproducible run identity
- **Location:** MQL5 `Core/Constants.mqh` (logic canonical identity definition)
- **Evidence:** `GS_LOGIC_CANONICAL` is a fixed string identifying a contract/document version (currently `GS-LOGIC-CONTRACT-V1|ADR-002|2026-12-19`), which is then hashed.
- **Requirement:** G-22 defines `logic_hash` as a versioned manifest of strategy source/logic and relevant build inputs.
- **Impact:** A behavior-changing source edit can occur without changing the fixed canonical string. Different strategy generations may therefore be assigned the same logic identity.
- **Required closure:** Define a deterministic logic manifest with explicit included paths, canonical serialization, file digests, versioning, and CI enforcement. Verify that behavior-affecting source changes alter `logic_hash`, while excluded documentation-only changes do not.

### GS-AUD-003 — Provisional constants identity is not enforced end-to-end

- **Severity:** High
- **Status:** VERIFIED / PARTIAL
- **Gate:** G3; O-06; selection eligibility
- **Locations:** MQL5 `Core/Constants.mqh`; coding contract; A05; evaluation protocol
- **Evidence:** The current implementation has a constants canonical string/hash, while A05 specifies that an incomplete or not-fully-approved constants identity must be PROVISIONAL and usable only for provenance/debugging.
- **Gap:** No verified end-to-end control was found proving that a provisional constants identity is marked in output and rejected from optimization selection, comparative pooling, and final candidate claims. No automated check was found proving every behavior-affecting `GS_*` constant is classified and traced to an approved decision.
- **Impact:** A run with unresolved behavior constants could be mistaken for a fully identified strategy configuration.
- **Required closure:** Inventory and classify every behavior-affecting constant; generate the provisional/complete status deterministically; persist it in run provenance; add ingest/selection rejection tests for provisional identities.

### GS-AUD-004 — CSV writer lacks complete escaping, failure checks, and concurrency proof

- **Severity:** Medium
- **Status:** VERIFIED
- **Gate:** B0 telemetry reliability; BC-05 / WP-07
- **Location:** `src/MQL5/Include/GoldScalper/Logging/CsvWriter.mqh`
- **Evidence:** The inspected writer has limited sanitization (notably run identifier handling); it does not provide complete delimiter, quote, CR, and LF escaping for arbitrary text fields. Return/error results for directory creation, seek, write, flush, and close are not comprehensively checked. Initialization can report success despite an earlier directory-creation failure. Output uses a shared/common location and no demonstrated multi-instance write coordination was found.
- **Impact:** Rows may be malformed, missing, truncated, or interleaved without a sufficiently observable failure path. This compromises telemetry completeness and downstream ingest.
- **Required closure:** Implement a single CSV escaping routine for all text fields; check and propagate every file-operation result; define writer ownership/locking or a safe per-instance file strategy; test concurrent instances, disk/path failure, partial write, flush failure, deinitialization, schema/header consistency, and error reporting.
- **Boundary:** This is a telemetry reliability issue. It must not be “fixed” by allowing logging failure to change trading decisions; ADR-002 logging remains passive.

### GS-AUD-005 — Python/MQL5 parity is not driven by a single shared fixture contract

- **Severity:** High
- **Status:** VERIFIED / NOT VERIFIED for genuine MT5 provenance
- **Gate:** G3; BC-07; WP-03; WP-10
- **Locations:** `tests/fixtures/param_hash/`; `tests/python/test_param_hash.py`; MQL5 `Scripts/GoldScalper/Tests/ParamHashParity.mq5`; WP-03 progress
- **Evidence:** Python reads five repository `.set` fixtures. The MQL5 parity script hardcodes its own vector values/expected results. The two implementations therefore do not consume one shared vector source. The five repository fixtures are not established as genuine MT5/MetaEditor exports; WP-03 explicitly says genuine exports remain outstanding. Existing parity evidence uses legacy CONST_V1.
- **Impact:** Passing independent tests does not prove both implementations parsed and canonicalized the same exact input bytes and parameter values. Legacy parity is not G-22 production parity.
- **Required closure:** Obtain five genuine MT5 exports; preserve original bytes and provenance; define a machine-readable shared vector contract consumed by Python and MQL5 (or a deterministic generation step with verified artifact hash); test normal, off-grid precision, missing/default, malformed, boundary, and unknown-key cases as specified by the approved parser contract.

### GS-AUD-006 — Include lint does not yet enforce the approved dependency architecture

- **Severity:** Medium
- **Status:** VERIFIED / PARTIAL
- **Gate:** B0 architecture enforcement; BC-06
- **Locations:** `scripts/lint_includes.py`; `docs/coding/dependency-manifest.json`
- **Evidence:** CI lint scans MQL5 roots and resolves project include paths; 27 source files are scanned successfully. The dependency manifest is still proposed and is not yet the enforced source of layer/dependency constraints.
- **Impact:** A successful include-resolution lint does not prove that modules obey the ADR owner/dependency boundaries or that prohibited cross-layer dependencies are absent.
- **Required closure:** Approve the dependency manifest, connect it to the linter, validate source roots and module ownership, and add negative tests that deliberately introduce prohibited edges.

### GS-AUD-007 — MetaEditor evidence is not bound to the audited source SHA

- **Severity:** Medium
- **Status:** NOT VERIFIED for audited SHA
- **Gate:** B0 external build evidence; BC-09
- **Evidence:** Existing WP-09 compile evidence is bound to `4f8d719e...`, while this audit is pinned to `4a797364...`. CI is green on the audited SHA, but CI does not invoke MetaEditor.
- **Impact:** The audit cannot assert that the exact inspected source commit has been compiled by the target MetaEditor/MT5 toolchain.
- **Required closure:** Owner runs MetaEditor on an exact checkout of the target commit, records source SHA, MetaEditor build, terminal build, compiler output, and artifact identity. Re-run parity with the approved G-22 vectors; do not reuse legacy CONST_V1 results as proof.

### GS-AUD-008 — PR description and current repository-hygiene evidence are stale relative to WP-09

- **Severity:** Low
- **Status:** VERIFIED
- **Gate:** Governance / PR accuracy
- **Evidence:** PR #3 description still describes ZIP reconciliation as unresolved (including a stated difference count), whereas WP-09 records a completed archive inventory, overlap/unique-content comparison, and Owner-approved DEC-09 to retain the ZIP as a temporary historical snapshot.
- **Impact:** Reviewers may make decisions using stale PR metadata even though the current evidence has advanced.
- **Required closure:** Update PR description to reference WP-09 and DEC-09; retain the archive unchanged. This finding does not authorize archive deletion or relocation.

## 5. Prior audit finding reconciliation

The 2026-12-19 report is historical input, not a current defect list. The following disposition prevents resolved or superseded observations from being re-reported as active defects.

| Prior finding / group | Re-audit disposition | Current interpretation |
|---|---|---|
| G-14 confirmation-window count | **SUPERSEDED / RESOLVED at decision level** | Owner approved G-14 and incorporated the count boundary into ADR-002 §5.3. Dedicated automated acceptance evidence is still a separate follow-up. |
| G-22 hash identity hierarchy | **RESOLVED at decision level; implementation gap remains** | G-22 is approved/incorporated. GS-AUD-001/002/003 track implementation and evidence gaps, not a claim that G-22 remains undecided. |
| Register G-01..G-30 incomplete | **SUPERSEDED** | Current register contains G-01..G-30. Applicable decisions remain OPEN unless explicitly approved. |
| L-14 governance disposition absent | **SUPERSEDED at documentation level** | WP-11/Governance records provide the newer disposition trail; verify owner acceptance only if the current governance gate requires it. |
| ZIP/archive inventory and disposition absent | **RESOLVED** | WP-09 inventory complete; DEC-09 approves temporary retention. No deletion is authorized. |
| CV-02 circular split/manifest ordering | **DOCUMENTATION REMEDIATED / IMPLEMENTATION NOT VERIFIED** | Two-phase pre-run inventory/split and post-run manifest are specified. Runtime enforcement and dataset validation remain separate work. |
| CV-06 separate research-risk mode undefined | **SUPERSEDED as an assumed mode** | Current protocol explicitly does not assume a second research-risk behavior; G-24 remains an owner decision if such a mode is later proposed. |
| AR-01/AR-02 ownership overlap | **PARTIAL / OWNER BLOCKED** | A01 proposes TradePlanner, SignalBuilder, TradeMath, and ExitManager boundaries. G-29/G-30 remain OPEN; proposals are not effective strategy decisions. |
| TS-02 zone transition ambiguity | **OPEN / OWNER BLOCKED** | A02 provides a fuller matrix, but directional cells remain OPEN under G-16. |
| TS-03/TS-04 basket terminal and partial execution | **OPEN / OWNER BLOCKED** | A03 clarifies states and event families; G-19/G-20 still require owner decisions. |
| CV-01 counterfactual convention | **OPEN / OWNER BLOCKED** | A06/protocol require counterfactuals for relevant T2 selection, but exact horizon, price side, entry/exit, R, censoring, and aggregation remain G-23. |
| CV-07 optimizer pass accounting | **PARTIAL / OWNER BLOCKED** | Job/pass ledger model is specified; MT5 pass enumeration and G-27 acceptance remain outstanding. |
| Old B0 gate claims | **RECONCILED** | WP-11 explicitly says G1 PASS, G2 PASS, G3 PARTIAL, G4 PASS for its specified SHA, G5 PASS. These must not be generalized to every later SHA. |

## 6. Current decision and architecture blockers

These are not implementation defects to be “fixed” by coding around an OPEN decision. They remain explicit owner prerequisites.

| Decision | Current status / effect |
|---|---|
| G-13 | DD tier thresholds, comparison operators, hysteresis |
| G-15 | T5 retry, plan refresh, gap/session behavior |
| G-16 | Zone directional transitions and ranking/orientation |
| G-17 | Pivot-bar touch and touch eligibility details |
| G-19 | Basket terminal events, pending behavior, cooldown start |
| G-20 | Partial fill/close, spread/margin defer/skip, broker retry |
| G-21 | Friday close source, offset, pending cancellation, daily flatten basis |
| G-23 | Counterfactual convention and leakage controls |
| G-24 | Whether a separate research-risk mode is required |
| G-25 | Inferential, stability, stress, and regime policy |
| G-26 | Frozen split, purge/embargo, holdout and state-reset policy |
| G-27 | MT5 optimizer job/pass accounting |
| G-28 | Log floor boundary |
| G-29 | MinRR decision owner/stage |
| G-30 | Shared formula contract and live-value ownership |

Roadmap prerequisites must be checked batch by batch. No B1–B8 work should assume that a proposed amendment is effective merely because a draft exists.

## 7. Acceptance gate summary

| Gate / area | Re-audit status | Reason |
|---|---|---|
| Repository/branch identity | PASS | Exact branch commit inspected |
| CI on audited SHA | PASS | Push and PR Actions runs succeeded |
| Include resolution lint | PASS | 27 MQL5 files scanned |
| Python test suite | PASS | 34 passed |
| MetaEditor compile on audited SHA | NOT VERIFIED | Existing compile evidence is bound to another SHA |
| G-22 parameter identity implementation | PARTIAL | Legacy CONST_V1 remains active |
| Logic manifest/hash | NOT VERIFIED / GAP | Fixed contract string is not a source manifest |
| Constants provisional enforcement | PARTIAL | End-to-end selection exclusion not demonstrated |
| CSV robustness | PARTIAL | Failure/concurrency/escaping tests outstanding |
| Genuine MT5 fixture provenance | NOT VERIFIED | Five genuine exports outstanding |
| Shared Python/MQL5 vectors | NOT VERIFIED | MQL5 vectors hardcoded separately |
| Dependency architecture lint | PARTIAL | Include resolution exists; layer manifest not enforced |
| Strategy correctness/performance | OUT OF SCOPE / NOT ESTABLISHED | B0 is a non-trading foundation |

**Overall B0 status: PARTIAL — NOT READY FOR MERGE.**

## 8. Remediation sequence

Recommended order; no code changes are authorized by this report alone.

1. **WP-02 / GS-AUD-001:** finish owner-approved scales/tolerance and implement canonical G-22 identities.
2. **WP-05 / GS-AUD-002/003:** implement logic/constants manifests and enforce provisional status.
3. **WP-10 / GS-AUD-005:** establish one shared parity vector contract and five genuine MT5 exports.
4. **WP-07 / GS-AUD-004:** harden CSV writer and add runtime/failure/concurrency tests.
5. **WP-06 / GS-AUD-006:** approve and enforce dependency manifest in CI.
6. **External evidence / GS-AUD-007:** compile and run parity on the exact candidate SHA using the target MetaEditor/MT5 environment.
7. **Governance / GS-AUD-008:** reconcile PR description with WP-09 and DEC-09.
8. Re-run independent audit against the new candidate SHA; close findings only with linked evidence.

## 9. Merge recommendation

- Keep PR #3 in **Draft**.
- Keep Issue #2 **open**.
- Do not merge based solely on green CI.
- Do not treat legacy hash/parity outputs as G-22 production identity evidence.
- Do not use PROVISIONAL constants identity or unverified run provenance for optimization selection, comparative pooling, or final candidate claims.
- Do not delete or relocate the historical ZIP; DEC-09 currently approves temporary retention.
- Preserve all OPEN owner decisions; do not introduce defaults to unblock coding.

## 10. References

- [Audited branch](https://github.com/yudhaforex88-cmyk/goldscalper-ea/tree/build/b0-foundation)
- [Audited commit](https://github.com/yudhaforex88-cmyk/goldscalper-ea/commit/4a7973644f07517792137379b44668d134aed8f727ca16214fffce0f79aaaac7)
- [PR #3](https://github.com/yudhaforex88-cmyk/goldscalper-ea/pull/3)
- [Issue #2](https://github.com/yudhaforex88-cmyk/goldscalper-ea/issues/2)
- [CI PR run #50760242615](https://github.com/yudhaforex88-cmyk/goldscalper-ea/actions/runs/50760242615)
- [CI push run #50760236238](https://github.com/yudhaforex88-cmyk/goldscalper-ea/actions/runs/50760236238)
- `docs/audit/independent-audit-report-2026-12-19.md`
- `docs/audit/independent-audit-handoff.md`
- `docs/audit/remediation-register-2026-12-20.md`
- `docs/audit/wp-03-set-reader-progress-2026-12-21.md`
- `docs/audit/wp-09-repository-inventory-2026-12-21.md`
- `docs/audit/wp-11-documentation-reconciliation-2026-12-21.md`
- `docs/audit/evidence/WP-09-EVIDENCE-2026-12-21.md`
- `docs/adr-002-alur-logika.md` §5.3 and §8.4
- `docs/amendments/ADR-002-A01-decision-ownership.md` through `ADR-002-A06-csv-schema.md`
- `docs/coding/ADR-CODING-B0.md`
- `docs/coding/implementation-roadmap.md`
- `docs/evaluation/csv-evaluation-protocol.md`
- `docs/evaluation/dataset-manifest-spec.md`
- `docs/evaluation/trial-ledger-spec.md`

---

**Audit limitation:** This is an independent source/document/CI evidence review of the specified repository snapshot. It is not a MetaEditor runtime certification, a broker execution test, a strategy backtest, or a statistical validation of trading performance.
