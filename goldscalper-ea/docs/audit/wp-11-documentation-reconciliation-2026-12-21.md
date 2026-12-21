# WP-11 Documentation Reconciliation — 2026-12-21

**Branch:** build/b0-foundation  
**Baseline before this package:** 09d0203d4a2e7aa4bf8d117666df47cc9f88f632f398584caf323f42b75be808  
**Status:** DOCUMENTATION RECONCILIATION COMPLETE — final commit CI rerun tracked separately.

## 1. Scope

WP-11 reconciles documentation claims with the approved ADR hierarchy, the current legacy B0 hash implementation, verified CI/MetaEditor evidence, and the remaining hold points. No MQL5/Python source, strategy logic, trading rule, parameter value, CSV schema, or hash implementation was changed.

## 2. Files updated

### goldscalper-ea/README.md

- Reclassified docs/param-hash.md as a legacy GS-PARAM-HASH-V1 implementation note, explicitly not the approved G-22 contract.
- Identified ADR-002 §8.4 as the approved hash identity contract and documented that B0 source remains on the legacy implementation pending a separate approved migration plan.
- Corrected the description of docs/open-items.md: it tracks decision status, not a list in which every G-01..G-30 item remains OPEN. G-22 is APPROVED; parameter scales/tolerance remain OPEN.
- Clarified that the G-22 decision from A05 is approved and incorporated while other amendment material remains non-normative until approved/incorporated.
- Added distinctions for the approved coding-remediation ADR, the Proposed coding specification, and the evidence directory.
- Identified the 2026-12-20 remediation register as a dated snapshot rather than a live status view.

### goldscalper-ea/docs/coding/ADR-CODING-B0.md

- Replaced the stale presentation of CI run #15 as a current unresolved checkout issue. It is now identified as historical and superseded by successful remediation runs.
- Recorded successful runs #143/#144 on source commit 4f8d719eecbdf1c1b4a8e34fed36a33bb5f498b646ee6142a8dc25df10845449.
- Recorded successful push/PR runs #50724370575/#50724375205 on documentation/evidence HEAD 09d0203d4a2e7aa4bf8d117666df47cc9f88f632f398584caf323f42b75be808.
- Recorded the #50724370575 job details: Python syntax, include lint and pytest succeeded; lint scanned 27 MQL5 sources and pytest reported 19 passed.
- Linked the actual Owner-supplied MetaEditor evidence and accurately described its boundaries: compile evidence is bound to source commit 4f8d719e; MetaEditor/terminal build numbers were not supplied; 5/5 vectors are legacy CONST_V1, not full G-22 parity.
- Replaced stale gate labels with evidence-based status as of the recorded HEAD: G1 PASS, G2 PASS, G3 PARTIAL, G4 PASS on the specified SHA, and G5 PASS for WP-09.

## 3. Authority and evidence distinctions

The documentation now distinguishes:

- **Normative strategy/architecture source:** ADR-002, including approved G-22 identity definitions in §8.4.
- **Approved remediation plan:** ADR-CODING-REMEDIATION-B0. It authorizes work packages within its scope, but does not approve strategy changes or bypass individual hold points.
- **Proposed coding specification:** docs/coding/ADR-CODING-B0.md. It is subordinate to ADR-002 and is not itself proof of implementation or test completion.
- **Legacy implementation note:** docs/param-hash.md. It records current GS-PARAM-HASH-V1 behavior for reproducibility; it is not the G-22 normative contract.
- **Implemented/verified behavior:** described only where source or exact-commit test evidence supports the claim.
- **Owner decisions and audit proposals:** OPEN/PROPOSED items remain non-normative until explicitly approved and incorporated as required.

## 4. Internal path/link check

All 17 repository-relative documentation paths listed in the README document index were checked against the recursive Git tree at the baseline. All 17 targets exist, including the directory references docs/amendments/, docs/governance/, and docs/audit/evidence/.

The README's rendered Markdown link to docs/governance/project-roles-and-workflow.md also resolves to an existing tracked file.

No broken internal link was found in the checked README document index/link set.

## 5. Verification snapshot and limits

CI baseline and final WP-11 documentation commit:
- [Push #50724370575](https://github.com/yudhaforex88-cmyk/goldscalper-ea/actions/runs/50724370575) and [PR #50724375205](https://github.com/yudhaforex88-cmyk/goldscalper-ea/actions/runs/50724375205) — success on baseline SHA 09d0203d4a2e7aa4bf8d117666df47cc9f88f632f398584caf323f42b75be808.
- [Push #50725202994](https://github.com/yudhaforex88-cmyk/goldscalper-ea/actions/runs/50725202994) and [PR #50725207557](https://github.com/yudhaforex88-cmyk/goldscalper-ea/actions/runs/50725207557) — success on WP-11 documentation HEAD 6ea4312a7bbd8e25d7ffc16406aa7286c1c96363f3f2e314bc8eabd9c288fa07.
- The #50725202994 job log reports Python syntax, include lint and pytest all succeeded; 27 MQL5 source files scanned and 19 Python tests passed in 0.07s.

MetaEditor evidence:
- The Owner's 2026-12-21 11:52 WITA compile/parity rerun is recorded in docs/audit/evidence/WP-09-EVIDENCE-2026-12-21.md.
- The compile is bound to source commit 4f8d719e... through local detached-HEAD SHA, clean working tree and normalized text comparison of 27 MQL5 source files.
- Both GoldScalper.mq5 and ParamHashParity.mq5 compiled with 0 errors and 0 warnings.
- G3 remains PARTIAL because current test vectors use legacy CONST_V1; no claim of G-22 production hash parity is made.

The two successful runs #50725202994/#50725207557 validate the WP-11 documentation commit 6ea4312a. A subsequent bookkeeping-only update to docs/coding/ADR-CODING-B0.md was committed as 846c515637c6ecfb5cb3ceed8e75abe1186cf6ba938f16b41d538b681d6f7f33; that later commit requires its own CI result before it is described as CI-verified.

## 6. Remaining work and hold points

WP-11 does not close or bypass:
- **WP-03:** duplicate-key policy, unknown-key policy, step-validation semantics, and five genuine MT5-exported .set fixtures remain outstanding.
- **WP-05:** logic/constants manifest design and G-28 log_floor disposition remain dependent on Owner decisions.
- **WP-08:** final RejectReason/ExitReason and CSV token taxonomy remains dependent on DEC-10.
- **WP-07:** CsvWriter runtime/failure/concurrency tests still require implementation and Owner MT5 validation.
- **WP-02:** scaled-integer values, tolerances, canonical serialization and separate implementation plan remain hold points under G-22.
- **WP-10:** the .gitignore fixture exception is present, but a truly shared, single-source test-vector contract for Python and MQL5 has not been completed. The MQL5 parity script currently hard-codes its vector values.

## 7. Disposition

**WP-11 documentation reconciliation: COMPLETE.**  
This completion means the documentation items in WP-11 were reconciled; it does not mean B0 is complete. No source-code, strategy, input parameter, archive, or repository-layout changes were made.
