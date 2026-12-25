# Technical Audit Report — PR #8 F-01 / F-02 / A12

**Review type:** Internal Technical Review — Exact-SHA  
**Repository:** `yudhaforex88-cmyk/goldscalper-ea`  
**Pull request:** #8  
**Base branch:** `docs/g22-document-control`  
**Base SHA:** `3d7bf1c193992c21afb48b4eb1d128478646c29a2dfaacd7894ce3d0964f90ac`  
**Head branch:** `docs/b1-account-clock-design`  
**Reviewed Head SHA:** `4a785b8a07a43b1840a16995072df925b7dc99511fd22b9868d0b0c3c372d077`  
**Review date:** 2026-12-25  
**Authority:** Project Owner decision and F-01/F-02 handoff dated 2026-12-25.

## 1. Executive verdict

**VERIFIED WITH NON-BLOCKING FINDINGS**

The exact reviewed HEAD contains the required Owner-approved F-01 netting ownership and F-02 whole-OP lifecycle accounting requirements in A12, ADR-002, the B1 specification, the decision register, open-items index, implementation roadmap and acceptance scenarios.

- F-01 acceptance coverage: **10/10 documented**.
- F-02 acceptance coverage: **12/12 documented**.
- Required arithmetic: **PASS** — (+100-80-2-15=+3), not (-97).
- A11 remains present as historical evidence; A12 is recorded as the controlling current F-01/F-02 decision.
- The requested comparison reports 50 commits ahead and 0 behind.
- Exact-HEAD GitHub Actions PR CI run #421 completed successfully.
- No MQL5 source implementation, parameter inventory, optimizer range/step, or CSV schema change is present in the Base-to-Head changed-file list.

Two low-severity documentation clarity findings are recorded below. Neither changes the substantive F-01/F-02 decision outcome. They should be reconciled in the normal Build Chat documentation workflow.

This verdict is technical verification only. It is not Project Owner acceptance, merge authorization, source-implementation authorization or release authorization.

## 2. Exact review target and repository comparison

GitHub PR metadata and workflow run #421 both identify the requested base and head SHAs. The PR head at the time of this review exactly matched the supplied Head SHA.

Commit comparison:
- Status: ahead
- Ahead by: 50
- Behind by: 0
- Merge base: supplied Base SHA

The repository stores the project beneath the `goldscalper-ea/` directory. All inspected paths below include that repository prefix.

## 3. Files inspected

1. `goldscalper-ea/docs/adr-002-alur-logika.md`
2. `goldscalper-ea/docs/amendments/ADR-002-A11-weekly-break-daily-unknown-gold-spread-units.md`
3. `goldscalper-ea/docs/amendments/ADR-002-A12-netting-ownership-whole-op-lifecycle-pl.md`
4. `goldscalper-ea/docs/superpowers/specs/2026-12-24-b1-account-clock-specification.md`
5. `goldscalper-ea/docs/decisions/strategy-decision-register.md`
6. `goldscalper-ea/docs/open-items.md`
7. `goldscalper-ea/tests/scenarios.md`
8. `goldscalper-ea/docs/coding/implementation-roadmap.md`

Additional scope-control inspection:
- `goldscalper-ea/docs/parameter-inventory.md` at the reviewed HEAD and baseline.
- Base-to-Head changed-file list.
- PR #8 metadata, review submissions, commit status and Actions run/job metadata.

## 4. F-01 acceptance matrix

| ID | Acceptance requirement | Result | Evidence |
|---|---|---|---|
| F01-AC01 | Hedging behavior unchanged | PASS | A12 §2; B1 §3.4; scenarios 32 |
| F01-AC02 | Netting requires exclusive ownership per managed symbol | PASS | A12 §2; B1 §3.4; scenarios 32 |
| F01-AC03 | Existing-position continuity verified before resume | PASS | Stable position identifier + relevant deal history; B1 §3.4; scenarios 34–35 |
| F01-AC04 | Manual transaction triggers MIXED/UNKNOWN | PASS | A12 §2; B1 §3.4; scenario 33 |
| F01-AC05 | Other-EA transaction triggers MIXED/UNKNOWN | PASS | A12 §2; B1 §3.4; scenario 34 |
| F01-AC06 | Block new exposure and pending fills | PASS | A12 §2; B1 §3.4; scenarios 33–36 |
| F01-AC07 | Never automatically close/partially close/reverse/modify aggregate position under MIXED/UNKNOWN | PASS | A12 §2; B1 §3.4; scenarios 33, 37 |
| F01-AC08 | Preserve existing broker-side protective orders unchanged | PASS | A12 §2; B1 §3.4; scenario 37 |
| F01-AC09 | Critical diagnostic identifies affected symbol and ownership failure | PASS | A12 §2; B1 §3.4; scenario 38 |
| F01-AC10 | Recovery only after flat symbol and revalidated exclusive ownership | PASS | A12 §2; B1 §3.4; scenario 38 |

**Assessment:** The documentation correctly rejects Magic Number as sole proof of ownership of aggregate netting volume. It requires stable position identifiers, deal-history continuity and monitoring of external transactions. The fail-closed protection applies per affected symbol. The F-01 guard explicitly has precedence over accounting-driven closure.

## 5. F-02 acceptance matrix

| ID | Acceptance requirement | Result | Evidence |
|---|---|---|---|
| F02-AC01 | Include all realized partial-exit P/L | PASS | A12 §3; B1 §6.6; scenario 39 |
| F02-AC02 | Include remaining floating P/L | PASS | A12 §3; B1 §6.6; scenario 39 |
| F02-AC03 | Account realized swap and current remaining-position swap separately | PASS | A12 §3; B1 §6.6; scenario 44 |
| F02-AC04 | Include attributable entry and exit commissions/fees | PASS | A12 §3; B1 §6.6; scenarios 42–43 |
| F02-AC05 | Count each accounting component exactly once | PASS | A12 §3; B1 §6.6; scenarios 45 |
| F02-AC06 | Require stable position identifiers and explicit unique OP mapping | PASS | A12 §3; B1 §6.6; scenario 43 |
| F02-AC07 | Incomplete deal history => UNKNOWN | PASS | A12 §3; B1 §6.6; scenario 46 |
| F02-AC08 | Ambiguous/unassignable costs => UNKNOWN | PASS | A12 §3; B1 §6.6; scenario 47 |
| F02-AC09 | Exclude hypothetical future closing costs | PASS | A12 §3; B1 §6.6 |
| F02-AC10 | Negative CLOSE; zero/positive DO NOT CLOSE under losing-OP rule | PASS | A12 §3; B1 §6.5–6.6; scenario 48 |
| F02-AC11 | Accounting UNKNOWN closes only when F-01 ownership is verified | PASS | A12 §3; B1 §6.5; scenario 48 |
| F02-AC12 | Required arithmetic yields +3, not -97 | PASS | A12 §3; ADR-002 §5.5; B1 §6.6; scenario 49 |

### Mandatory arithmetic

`Realized partial-exit P/L +100`  
`Remaining floating P/L -80`  
`Realized swap -2`  
`Attributable commissions/fees -15`

`Whole-OP net P/L = +100 - 80 - 2 - 15 = +3`

The remaining-volume-only result `-97` is explicitly rejected. The specified formula correctly includes realized trade P/L from exited volume and remaining floating P/L, while separating realized swap from current position swap.

### DAILY_FLATTEN precedence

1. If F-01 ownership is verified: negative whole-OP P/L closes; zero or positive does not close under the losing-OP rule.
2. If accounting is UNKNOWN and ownership is verified: close during DAILY_FLATTEN.
3. If ownership is MIXED/UNKNOWN: do not close, partially close, reverse or modify the aggregate position, even if accounting is UNKNOWN. Preserve broker-side protection and require Owner/operator intervention.

This ordering is consistent across A12, ADR-002 §5.5 and B1 §§6.5–6.6.

## 6. Documentation and governance consistency

### 6.1 A11 / A12 history

A11 is retained as a distinct 2026-12-24 historical amendment. A12 is a separate 2026-12-25 amendment and explicitly identifies itself as the controlling current decision for F-01 netting ownership and the refined F-02 whole-OP accounting rule. The Base-to-Head comparison lists A11 as added, not modified; A12 is separately added.

### 6.2 ADR-002 incorporation

ADR-002 contains:
- F-01 normative text in §5.5 and its dated amendment history.
- F-02 whole-OP formula and precedence in §5.5.
- A12 history and approval records in §12–§13.
- Explicit references to ARCH-02/A12 and F-01/F-02 incorporation.

A12 states that it does not authorize source implementation, merge or release.

### 6.3 Decision Register and open-items

The register records:
- G-01 remains OPEN.
- G-02 and G-06 remain incorporated through their prior Owner decisions.
- G-21 is incorporated with the 2026-12-25 A12 whole-OP accounting refinement.
- ARCH-02 records exclusive netting-symbol ownership as an architecture decision separate from G-01 through G-30.

The open-items index identifies ARCH-02/A12 and the F-02 refinement, and explicitly says architecture decisions do not change the status of G-01 through G-30. No unrelated G-series decision change was identified in the inspected register.

### 6.4 Parameters, source and CSV scope

The Base-to-Head comparison contains no change to:
- `docs/parameter-inventory.md` (locked v0.1 baseline).
- MQL5 source files.
- Optimizer ranges or steps.
- CSV schema files.

The locked parameter inventory was inspected and retains its locked-baseline declaration and existing `InpMinSwingM5Atr` fixture/step discrepancy. No A12-driven parameter change was introduced. A separate parameter-inventory status addendum is not a modification of the locked v0.1 baseline.

### 6.5 Roadmap and test scenarios

The B1 roadmap requires account margin-mode validation, stable position/deal ownership continuity, external transaction monitoring, fail-closed MIXED/UNKNOWN handling, broker-side protection preservation, explicit OP-to-position mapping and single-count lifecycle accounting. It requires exact-HEAD audit and Project Owner acceptance/merge before the B1 implementation branch starts.

The B1 specification lists every F01-AC01–F01-AC10 and F02-AC01–F02-AC12 acceptance ID. `tests/scenarios.md` adds scenarios 32–38 for F-01 and 39–49 for F-02, including the required arithmetic fixture.

## 7. Findings

### AUD-PR8-F01-F02-01 — B1 decision-summary heading has an incorrect amendment/date scope

- **Severity:** LOW — non-blocking documentation consistency.
- **File:** `goldscalper-ea/docs/superpowers/specs/2026-12-24-b1-account-clock-specification.md`
- **Line:** 413.
- **Evidence:** The heading says the following decisions are incorporated through A09/A10/A11 dated 2026-12-24, but the table immediately below includes F-01/A12 and F-02/A12, approved on 2026-12-25.
- **Impact:** The normative decision text is present and correctly attributed in the rows; the heading's date/amendment scope is stale and can confuse document provenance.
- **Recommended correction:** Limit the heading to G-02/G-06/G-21 through A09/A10/A11, then separately identify F-01/F-02 through A12 dated 2026-12-25.
- **Disposition:** OPEN — non-blocking. Not declared closed.

### AUD-PR8-F01-F02-02 — Earlier DAILY_FLATTEN summary wording remains alongside the A12 whole-OP rule

- **Severity:** LOW — non-blocking normative clarity.
- **File:** `goldscalper-ea/docs/adr-002-alur-logika.md`
- **Lines:** 233–234; controlling refinement at lines 245–251.
- **Evidence:** The earlier A11-era summary describes floating position profit, current swap and attributable commissions/fees, without expressly listing realized partial-exit trade P/L and realized swap. The later F-02/A12 block correctly adds those lifecycle components and expressly rejects remaining-volume-only accounting. A12 also states that it refines/supersedes the earlier less-detailed F-02 wording.
- **Impact:** A12's precedence is stated, so the required whole-OP formula is recoverable and consistently repeated in the B1 specification. However, the earlier summary remains adjacent in the normative section and should not be mistaken for a competing complete formula.
- **Recommended correction:** Mark the earlier A11 DAILY_FLATTEN accounting wording as superseded by A12, or replace its accounting sentence with a direct reference to the whole-OP formula in the F-02/A12 block. Preserve the A11 historical amendment unchanged.
- **Disposition:** OPEN — non-blocking. Not declared closed.

No critical or high-severity documentation defect was identified in the requested F-01/F-02 acceptance scope.

## 8. CI evidence and limitations

**Exact-HEAD GitHub Actions evidence:**
- Workflow: CI
- Event: `pull_request`
- Run: #421
- Run ID: `51718294619`
- Head SHA: `4a785b8a07a43b1840a16995072df925b7dc99511fd22b9868d0b0c3c372d077`
- Job: `python-and-source-lint`
- Job conclusion: SUCCESS

Successful steps included:
- Python syntax check.
- MQL5 include dependency lint.
- Documentation, immutable audit history and change-impact lint.
- Test suite.

The combined commit-status endpoint returned an empty statuses collection; the positive CI evidence above is the completed GitHub Actions PR workflow run and its successful job/steps.

**Limitations / not established by this CI:**
- No MetaEditor compilation evidence was produced by this documentation PR CI.
- No MT5 live runtime or transaction-event test was run.
- No Strategy Tester test of netting ownership or whole-OP lifecycle accounting was run.
- No cross-broker runtime validation was run.
- No implementation exists in this PR to demonstrate actual runtime enforcement of F-01/F-02.
- Repository ruleset listing returned an empty list; branch-protection/required-review enforcement was not independently established by this audit.
- The review-submission list contained COMMENTED submissions, not a formal APPROVED review on this exact HEAD.

CI success establishes repository/documentation validation only. It does not establish MQL5 behavior, accounting correctness at runtime, broker behavior, branch-protection compliance or release readiness.

## 9. Audit permissions and final boundary

This audit made no changes to source code, strategy, parameters, ADR/specification, decision register, open-items, roadmap or test scenarios. The only authorized publication is this append-only audit report under `docs/audit/`.

The report records technical verification and non-blocking findings only. The Project Owner retains final acceptance, risk decisions, merge and release authority. No source implementation, merge or release is authorized by this report.

**Final verdict: VERIFIED WITH NON-BLOCKING FINDINGS.**


## Erratum — acceptance-scenario cross-reference

The F-01 matrix row for **F01-AC09 (critical diagnostic identifies affected symbol)** should cite scenario **33**, which explicitly requires a critical diagnostic, with scenario 34 inheriting the same MIXED/UNKNOWN protection for other-EA transactions. The earlier matrix citation to scenario 38 was incorrect: scenario 38 verifies flat-symbol recovery and supports **F01-AC10**. This correction changes only the evidence cross-reference; the acceptance requirement and verdict are unchanged.


## Owner follow-up — Build Chat handoff (2026-12-25)

The Project Owner agreed with the audit's recommended next action.

**Build Chat is requested to perform documentation-only synchronization for the two findings below:**

1. **AUD-PR8-F01-F02-01 (LOW):** Correct the B1 specification decision-summary heading so the 2026-12-24 A09/A10/A11 approvals are distinguished from the 2026-12-25 F-01/F-02 A12 approval.
2. **AUD-PR8-F01-F02-02 (LOW):** Clarify in ADR-002 that the earlier A11-era DAILY_FLATTEN accounting summary is superseded/refined by the A12 whole-OP lifecycle P/L rule. Preserve the A11 amendment as unchanged historical evidence.

**Constraints for Build Chat:**
- Do not change the approved Owner decisions, strategy thresholds, parameters, optimizer ranges/steps, CSV schema or MQL5 source as part of this documentation synchronization.
- Do not rewrite or alter A11 historical evidence.
- Keep the two audit findings OPEN until the corrected documents are independently checked.
- After remediation, provide the exact new Base SHA and Head SHA for a fresh audit.
- This handoff is not approval to implement source code, merge PR #8 or release the EA.

**Audit status:** The original exact-SHA verdict remains **VERIFIED WITH NON-BLOCKING FINDINGS** for reviewed Head `4a785b8a07a43b1840a16995072df925b7dc99511fd22b9868d0b0c3c372d077`. The Owner's agreement does not close either finding or extend the reviewed scope to a later HEAD.
