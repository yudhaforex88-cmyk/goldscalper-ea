# Implementation Traceability Matrix v1 — GoldScalper EA

**Status:** WORKING BASELINE — documentation artifact; not an implementation authorization  
**Repository:** `yudhaforex88-cmyk/goldscalper-ea`  
**Source baseline:** PR #8, `docs/b1-account-clock-design`  
**Baseline Head:** `1f82f6408abb4f0190ebac6545e159e4c8ec7c4d315b4a503323bdd9985fc493`  
**Derived from:** Source of Truth Inventory v1 and the normative documents listed below  
**Branch:** `docs/implementation-traceability-v1`

> This matrix maps approved requirements to implementation and evidence. It does not approve strategy behavior, close OPEN decisions, authorize a batch, change parameters/schema, or authorize PR #8 merge. A row marked READY FOR CONTRACT RECONCILIATION is not permission to invent unresolved behavior.

## 1. Purpose and status vocabulary

The matrix establishes a traceable path:

`Normative source → Owner decision → amendment → module contract → source file → acceptance scenario → executable test → evidence`

Statuses used here:

- **INCORPORATED:** the governing decision is approved and present in the normative ADR.
- **APPROVED:** Owner approval exists, but incorporation must be checked separately.
- **OPEN:** no implementation default is permitted for the unresolved behavior.
- **PROPOSED:** not an implementation authority.
- **SKELETON:** source file exists but does not implement the required behavior.
- **PARTIAL:** some infrastructure or interface exists; the full acceptance contract is not met.
- **NOT VERIFIED:** the required evidence has not been produced for the exact source revision.
- **BLOCKED:** implementation of the specified behavior depends on an OPEN decision or prerequisite.
- **CONTRACT RECONCILIATION:** safe engineering work may clarify interfaces/dependencies without choosing strategy behavior.

## 2. Controlling sources

| Domain | Normative / controlling source | Supporting source | Rule |
|---|---|---|---|
| Strategy and architecture | `docs/adr-002-alur-logika.md` | Individually approved amendments A05, A07–A12 | ADR-002 text and per-decision status control; overall Proposed label does not erase incorporated sections |
| G-01…G-30 status | `docs/decisions/strategy-decision-register.md` | `docs/open-items.md` | Register controls decision status; OPEN means no inferred default |
| Amendment history | ADR-002 §§12–13 | `docs/amendments/` | Proposal or file existence alone does not confer normative authority |
| Parameter baseline | `docs/parameter-inventory.md` | Status addenda and `docs/parameters.md` | v0.1 is immutable; no silent membership/default/range/step changes |
| Runtime inputs | `src/MQL5/Include/GoldScalper/Config/Inputs.mqh` | Parameter inventory | Code is implementation evidence, not Owner approval |
| Hash contract | ADR-002 §8.4, A05/A07, G-22 | `ParamHashContract.mqh`, Python implementation/tests | Preserve GS-PARAM-HASH-V2 and one-ULP contract |
| B0 remediation | `docs/ADR-CODING-REMEDIATION-B0.md` | Coding roadmap/artifacts | B0 engineering controls remain distinct from strategy rules |
| Batch order | ADR-002 §9 and `docs/coding/implementation-roadmap.md` | `docs/roadmap.md` | Batch prerequisites are gates, not suggestions |
| CSV | ADR-002 §7 | `docs/csv-schema.md`, writer/consumers | Preserve G0 schema 1.1; A06 does not authorize schema 2.0 |
| Runtime behavior | Source at exact commit | Tests and environment evidence | Source proves implementation only |
| Audit | Exact-SHA files under `docs/audit/` | Remediation addenda | Audit findings do not become Owner decisions automatically |
| Evidence | `docs/audit/evidence/` | CI, MetaEditor, MT5, Tester logs | Evidence must identify exact source SHA and environment |
| Governance | `docs/governance/document-control-and-source-of-truth.md` | Owner-led review policy | Document/source change-impact and exact-SHA review apply |

## 3. Decision status map

| Decision(s) | Current status | Implementation treatment |
|---|---|---|
| ARCH-01 / A08 | APPROVED / INCORPORATED | B1 must be broker-neutral, profile-driven and fail-closed for unknown required metadata |
| G-02 / A09 | INCORPORATED | UTC trading-day key, inclusive 00:00:00 UTC boundary; historical server conversion requires validated versioned profiles |
| G-06 / A10–A11 | INCORPORATED | London/New York weekday union, normalized spread policy and projected margin policy; relative ATR test remains conditional on valid G-01 |
| G-14 | APPROVED / INCORPORATED | Exact 12-bar M5 confirmation boundary only; does not approve other A02 proposals |
| G-21 / A09–A12 | INCORPORATED | Friday/weekly-break guard and A12 whole-OP accounting; F-01 ownership guard takes precedence |
| G-22 / A05/A07 | APPROVED / INCORPORATED | Canonical 11-field parameter identity, GS-PARAM-HASH-V2, scale and one-ULP rule |
| G-01, G-03–G-05, G-07–G-13, G-15–G-20, G-23–G-30 | OPEN | Do not implement the undecided strategy semantics; prepare only neutral interfaces/test harnesses where separable |
| A01–A04 | DRAFT / PROPOSED / INCOMPLETE by scope | Not a blanket implementation authority |
| A06 | PROPOSED | No schema 2.0, new event families or changed field semantics from A06 alone |
| F-09 | PROPOSED | No excess-precision behavior change |

## 4. Module-level traceability

Scenario numbers refer to `tests/scenarios.md`. Scenario coverage is a specification reference, not proof that an executable test exists or has passed.

| Batch / module | Normative sections / contract | Decision / amendment | Source target | Baseline status | Acceptance trace | Executable test / evidence still required | Gate |
|---|---|---|---|---|---|---|---|
| B0 — shared types | ADR-002 §§2–3.3 | G-22; approved type/dependency conventions only | `Core/Types.mqh` | PARTIAL; not final runtime contract | Cross-module compile and type-contract cases; downstream scenarios | MQL5 compile, interface tests and exact-SHA audit | CONTRACT RECONCILIATION |
| B0 — utilities/hash | ADR-002 §8.4 | G-22, A05, A07 | `Core/Utils.mqh`, `Config/ParamHashContract.mqh` | Implemented foundation; preserve locked contract | Parameter/hash parity vectors | Python tests + MQL5 parity on exact source; retain existing evidence only for matching source SHA | PRESERVE / REGRESSION |
| B0 — clock foundation | ADR-002 §4.1 | G-02, A09 | `Core/Clock.mqh` | PARTIAL; `GS_NowGMT()` / new-bar helper do not prove historical conversion | Scenarios 8, 11–17; deterministic historical replay required | Profile-driven conversion tests, DST replay, MetaEditor/MT5 evidence | B1 |
| B0 — runtime config | ADR-002 §§8.1, 8.4 | G-22; parameter inventory v0.1 | `Config/Inputs.mqh`, `Config/Constants.mqh` | Existing baseline; not authorization to change values | Parameter identity and configuration snapshot tests | Existing G0/hash tests; verify no parameter drift | PRESERVE |
| B0 — passive G0 telemetry | ADR-002 §7 | G0 schema 1.1; A06 remains proposed | `Logging/CsvWriter.mqh` | Implemented baseline | G0 schema tests; logging failure must remain passive | Exact-source tests and MT5 file lifecycle evidence | PRESERVE |
| B1 — account profile | ADR-002 §§3.2, 3.4, 5.5; B1 spec | ARCH-01/A08, F-01/A12, G-02, G-06, G-21 | `Account/AccountProfile.mqh` | SKELETON | Scenarios 6, 32–38; broker/account capability and ownership cases | At least two validated broker profiles; account margin-mode, ownership continuity and external-transaction tests | B1 blocked until PR #8 accepted/merged and plan reconciled |
| B1 — broker profile resolver / symbol mapping | ADR-002 §3.4; B1 spec and portability addendum | ARCH-01/A08; G-06; G-21 | B1 profile/config implementation (exact path to be confirmed in reconciled design) | Design-only / no completed runtime implementation verified | Scenarios 6, 21–31; alias, unit, spec and unknown-profile cases | Fixed-offset and DST-changing profile replay; alias/suffix, point/digits/tick/contract/volume, FX and dated schedule tests | B1 |
| B1 — clock / UTC trading day | ADR-002 §4.1 | G-02/A09 | `Core/Clock.mqh` plus B1 profile adapter (final ownership to reconcile) | PARTIAL | Scenarios 8, 11–17; boundary and DST replay | Historical server-time conversion tests including exact 00:00 UTC boundary; deterministic replay | B1 |
| B1 — sessions / weekly interruption | ADR-002 §5.5 | G-06/A10–A11; G-21/A09–A12 | `Filters/SessionFilter.mqh` | SKELETON | Scenarios 7–8, 11–17, 21–31 | Session-union/DST/holiday/early-close/UNKNOWN tests; two-broker runtime evidence | B1/B5 |
| B1 — netting ownership continuity | ADR-002 §5.5 F-01 | ARCH-02/F-01, A12 | `Account/AccountProfile.mqh` and transaction monitor (exact module ownership to reconcile) | SKELETON / no continuity evidence | Scenarios 32–38 | Stable identifier/deal-history mapping, external transaction detection, MIXED/UNKNOWN fail-closed tests | B1/B6 |
| B1/B6 — whole-OP accounting inputs | ADR-002 §5.5 F-02 | G-21, A12 | Explicit OP-to-position mapping and accounting contract (module ownership to reconcile) | NOT IMPLEMENTED / not verified | Scenarios 18–20, 39–49 | Partial-exit, swap, commission/fee attribution, no-double-counting and UNKNOWN fixtures | B1/B6 |
| B2 — PivotFractal indicator | ADR-002 §§5.1–5.2 | G-01; pivot/no-repaint/buffer contract | `Indicators/GoldScalper/PivotFractal.mq5` | SKELETON; buffers not initialized; OnCalculate does not detect pivots | No dedicated scenario IDs currently establish full pivot contract | Deterministic fixture tests, buffer contract, repaint/look-ahead tests, MetaEditor compile and Tester evidence | BLOCKED: G-01 |
| B2 — PivotReader | ADR-002 §§2, 3.1, 5.1 | G-01; pivot/buffer contract | `Market/PivotReader.mqh` | SKELETON | Scenarios 1–2, 9 are downstream only | Confirmed-pivot ingestion, bar indexing, timeframe and no-repaint tests | BLOCKED: G-01 |
| B3 — ZoneEngine | ADR-002 §§2, 3.1, 5.1 | G-01, G-03, G-10, G-11, G-16, G-17; A02 only where approved | `Market/ZoneEngine.mqh` | SKELETON | Scenarios 1–2, 9 | Full state/orientation/close-class matrix; zone identity/counter/lock/pivot-touch tests | BLOCKED: OPEN decisions |
| B3 — ModeSwitch | ADR-002 §§2, 3.1, 5.2 | G-03, G-16; G-14 does not define zone semantics | `Signal/ModeSwitch.mqh` | SKELETON | Scenarios 1–2 | UTUH/TERTEMBUS/INVALID mapping and basket-mode immutability tests | BLOCKED: zone decisions |
| B4 — ScoreM30 | ADR-002 §§2, 3.1, 5.3 | G-05, G-28 | `Signal/ScoreM30.mqh` | SKELETON | No scenario currently proves score weights/normalization | Golden score fixtures after Owner approves components, weights and normalization | BLOCKED: G-05/G-28 |
| B4 — StructureM5 | ADR-002 §§2, 3.1, 5.3–5.4 | G-01, G-04, G-18, G-30 | `Market/StructureM5.mqh` | SKELETON | Scenarios 3, 4, 39–49 downstream | Deterministic pivot/structure fixtures and formula contract tests | BLOCKED: relevant decisions |
| B4 — PatternM5 | ADR-002 §§2, 3.1, 5.3 | G-18; G-14 only controls window count | `Signal/PatternM5.mqh` | SKELETON | G-14 boundary record; no complete pattern threshold scenario | Pin-bar, engulfing and minor-structure numerical fixtures after Owner decision | BLOCKED: G-18 |
| B4 — SignalBuilder | ADR-002 §§2–3.3, 5.3 | G-04, G-05, G-14, G-15, G-18, G-23, G-28, G-29; A01/A06 unresolved scope | `Signal/SignalBuilder.mqh` | SKELETON | Scenarios 9; G-14 acceptance record; scenario IDs for all rejection paths to be added | Signal lifecycle, rejection reason, conflict, retry and window-boundary tests | PARTIAL: G-14 only resolved |
| B5 — EquityGuard | ADR-002 §§3.1, 5.5, 6 | G-09, G-13, G-21/A12 | `Risk/EquityGuard.mqh` | SKELETON | Scenarios 5, 18–20, 39–49 | Cash-flow adjusted baseline and DD-tier/hysteresis tests after Owner decisions | BLOCKED: G-09/G-13 |
| B5 — LotCalculator | ADR-002 §§3.1, 5.4, 6 | G-04, G-13, G-30; parameter contract | `Risk/LotCalculator.mqh` | SKELETON | Scenarios 6, 24–25 | Risk/volume fixtures using active symbol specs; formula ownership tests | BLOCKED: formulas / DD |
| B5 — RiskGate | ADR-002 §§2–3.3, 4, 5.5–6 | G-02, G-06, G-07, G-09, G-13, G-21; A12 | `Risk/RiskGate.mqh` | SKELETON | Scenarios 5–8, 11–31, 32–49 | Guard precedence/bitmask, UNKNOWN fail-closed, OrderCheck and ownership interaction tests | PARTIAL policy; implementation blocked by G-07/G-09/G-13 |
| B5 — NewsFilter | ADR-002 §§3.1, 5.5 | A01/A04 proposals where relevant; approved news policy only | `Filters/NewsFilter.mqh` | SKELETON | Scenarios 4 and pending-cancel behavior | Event-window, stale/missing feed, protective-management tests based on approved contract | CONTRACT / policy verification |
| B5 — SpreadFilter | ADR-002 §5.5 | G-01, G-06/A10–A11 | `Filters/SpreadFilter.mqh` | SKELETON | Scenarios 21–31 | USD/oz normalization, FX direction, mass unit, points conversion, ATR validity and equality tests | PARTIAL policy; G-01 blocks relative test |
| B5 — SessionFilter | ADR-002 §5.5 | G-02, G-06, G-21; A09–A11 | `Filters/SessionFilter.mqh` | SKELETON | Scenarios 7–8, 11–17 | London/New York independent DST, union transition, dated exception and weekly schedule tests | B1/B5 |
| B6 — OrderExecutor | ADR-002 §§3.1, 5.4–5.5 | G-07, G-20, G-21; A12 ownership constraints | `Trade/OrderExecutor.mqh` | SKELETON | Scenarios 23–25, 32–38 | Request hash/approved GateDecision validation, OrderCheck, broker retcode and protective path tests | BLOCKED: G-07/G-20 |
| B6 — BasketManager | ADR-002 §§2–3.1, 5.4–5.5 | G-04, G-15, G-19, G-20, G-21, G-30; A03 proposed | `Trade/BasketManager.mqh` | SKELETON | Scenarios 2–5, 7, 11–20, 39–49 | Full basket/OP state-transition and pending cancellation/fill tests | BLOCKED: OPEN decisions |
| B6 — ExitManager | ADR-002 §§2–3.1, 5.4–5.5 | G-04, G-19, G-20, G-21, G-30; A03 proposed; A12 | `Trade/ExitManager.mqh` | SKELETON | Scenarios 2–5, 18–20, 32–49 | TP/BE/SL formula, ownership-safe close/modify and whole-OP DAILY_FLATTEN tests | BLOCKED: G-04/G-19/G-20/G-30 |
| B6 — event orchestration | ADR-002 §§2, 3.1, 4 | G-02, G-14, G-21 and all batch prerequisites | `Experts/GoldScalper/GoldScalper.mq5` | B0 bootstrap; OnTick has no trading logic | Scenarios 1–49 as integrated system | Event-order integration tests; compile, MT5 runtime and Tester replay | BLOCKED until batch contracts implemented |
| B6 — EventLogger | ADR-002 §§3.1, 7 | G0 1.1; G-08; A06 proposed | `Logging/EventLogger.mqh` | SKELETON | Scenarios covering rejection, fills, guard and lifecycle events | Passive event mapping and writer-failure isolation tests; no schema expansion without approval | G-08/schema gate |
| B7 — data/evaluation pipeline | ADR-002 §§7–8 | G-08, G-12, G-22, G-23, G-26; A06 proposed | Python tools/tests and CSV consumers | Existing G0 tooling only; later groups not implemented | Scenarios plus approved evaluation fixtures | Schema/manifest/ledger tests, data quality and reproducible analysis tests | BLOCKED: OPEN decisions |
| B8 — optimization/validation | ADR-002 §8 and approved research protocol | G-25, G-26, G-27 plus all prior gates | Optimizer/evaluation tooling and evidence | NOT READY | No acceptance claim until protocol frozen | Pass accounting, holdout/embargo, statistical/stress/regime tests, forward evidence | BLOCKED |

## 5. B1 acceptance evidence checklist

B1 is not runtime-accepted by documentation or CI alone. The following evidence must be produced against the exact implementation SHA:

| ID | Requirement | Required executable evidence | Status at inventory baseline |
|---|---|---|---|
| B1-E01 | Runtime broker/company/server identity | MT5 runtime capture and deterministic identity tests | NOT VERIFIED |
| B1-E02 | Versioned broker profile resolution | Positive, unknown, stale, partial and conflicting profile tests | NOT VERIFIED |
| B1-E03 | Historical server-time → UTC conversion | Fixed-offset and DST-changing dated replay, including transition boundaries | NOT VERIFIED |
| B1-E04 | UTC trading-day key / rollover | Exact 00:00:00 UTC inclusive boundary and swap-rollover separation tests | NOT VERIFIED |
| B1-E05 | Account capability and margin mode | Hedging/netting/exchange classification tests | NOT VERIFIED |
| B1-E06 | Netting ownership continuity | Stable position identifier + deal-history continuity and external-transaction tests | NOT VERIFIED |
| B1-E07 | Symbol mapping/specification | Alias/suffix and point/digits/tick/contract/volume-step/currency tests | NOT VERIFIED |
| B1-E08 | Regular sessions and dated exceptions | Broker/symbol session, holiday, maintenance and early-close replay | NOT VERIFIED |
| B1-E09 | London/New York weekday union | Independent DST, inclusive start/exclusive end, union transition tests | NOT VERIFIED |
| B1-E10 | Unknown/stale/partial/conflicting metadata | Fail-closed new exposure while protective management remains available | NOT VERIFIED |
| B1-E11 | Whole-OP accounting inputs | OP-to-position identity and unique deal/fee/swap attribution fixtures | NOT VERIFIED |
| B1-E12 | Cross-broker determinism | At least two distinct validated broker profiles; repeatable normalized-event replay | NOT VERIFIED |

Exness is a sample profile only. An Exness-only smoke test cannot satisfy B1-E12.

## 6. Dependency and module-contract reconciliation queue

ADR-002 §3.1 is controlling. Before module bodies are written, reconcile source header comments and include/dependency declarations to this exact contract:

| Module | Required dependency boundary from ADR-002 §3.1 | Reconciliation action |
|---|---|---|
| SignalBuilder | ModeSwitch, ScoreM30, PatternM5, ZoneEngine (read) | Correct header/include manifest; preserve SignalBuilder ownership of accepted/rejected signal |
| RiskGate | Filters, EquityGuard, LotCalculator, AccountProfile, ZoneEngine (read status) | Correct header/include manifest; preserve guard aggregation and gate ownership |
| BasketManager | RiskGate, OrderExecutor, StructureM5, ZoneEngine, ModeSwitch (read) | Correct header/include manifest; do not move strategy decisions into executor |
| ExitManager | OrderExecutor, StructureM5, ZoneEngine, NewsFilter, SessionFilter, EquityGuard | Correct header/include manifest; preserve protective path |
| OrderExecutor | Core only | Remove/avoid RiskGate dependency; validate approved GateDecision and request_hash at Open boundary |
| EventLogger | CsvWriter; called by EA only | Correct header/include manifest; no module-to-module logger dependency |

Any additional dependency or ownership change requires an explicit design reconciliation and, if it changes normative architecture, an approved ADR amendment before implementation.

## 7. Evidence-class separation

| Evidence class | What it can establish | What it cannot establish |
|---|---|---|
| Python unit/integration tests | Tested Python behavior and contracts | MQL5 compilation or MT5 runtime |
| MQL5 include lint | Include/dependency syntax and declared boundaries | Semantic correctness or compilation |
| GitHub CI | Exact workflow checks on its event SHA | MetaEditor compile, runtime, profitability or forward readiness |
| MetaEditor compile | Compiler acceptance for the exact source/environment | Correct runtime behavior or strategy validity |
| MT5 runtime smoke test | Observed behavior in the recorded terminal/account/symbol environment | Cross-broker portability or strategy performance |
| Strategy Tester replay | Behavior under the recorded tester data/model/settings | Live execution quality or profitability outside tested conditions |
| Two-broker acceptance | Tested portability across the named validated profiles | Universal support for every broker |
| Forward/demo test | Observed behavior in the recorded forward environment | Guaranteed future performance or live readiness |
| Exact-SHA technical audit | Traceability and review findings against the inspected commit | GitHub human approval or Owner acceptance |

## 8. Work sequence and gates

1. Complete this matrix and verify every path/status against the baseline.
2. Reconcile module dependency declarations and shared interface contracts without adding strategy semantics.
3. Prepare a batch-specific implementation plan with exact prerequisites, acceptance tests and evidence requirements.
4. Do not start B1 source implementation until PR #8 has passed exact-Head Audit Chat review, explicit Owner acceptance and merge, and the implementation plan is reconciled to the final ADR/specification.
5. Do not start B2/B3/B4/B5/B6 strategy behavior while the listed OPEN decisions remain unresolved. Neutral scaffolding is allowed only where it cannot encode an assumed decision.
6. For every implementation batch, use a separate scoped branch, exact-SHA tests, evidence and Audit Chat review.
7. Owner acceptance and merge authorization remain separate explicit decisions.

## 9. Known matrix limitations / next reconciliation

- The inventory gives the 18 skeleton module names, but exact per-module source paths and current blob identities must be rechecked at the implementation branch before coding.
- Some B1 subcomponents (profile resolver, symbol mapping, schedule exceptions, ownership transaction monitor and whole-OP accounting ledger) may not yet have dedicated source files. Do not assume the file layout; settle ownership and paths during B1 contract reconciliation.
- Scenario IDs 1–49 are documented acceptance scenarios, not evidence that executable tests exist. Add executable tests and additional scenario rows where a contract has no deterministic scenario.
- This matrix is a traceability baseline. Update it additively as contracts, tests and evidence are completed; do not mark a row implemented or verified without exact-SHA evidence.

## 10. Initial disposition

**Implementation Traceability Matrix v1: WORKING BASELINE.**

**Current implementation status:** B0 foundation exists; G0 telemetry/hash infrastructure is present; B1 runtime and strategy implementation remain incomplete. The main EA has no trading flow in `OnTick()`; the identified strategy modules and PivotFractal remain skeletons as recorded in Source of Truth Inventory v1.

**No MQL5 source, strategy rule, parameter, CSV schema, Owner decision, PR #8 state, or merge state is changed by this document.**


## 11. Module contract reconciliation companion

The detailed engineering ownership, proposed shared data contracts, interface boundaries, dependency rules, and contract acceptance cases are recorded in [Module Contract Reconciliation v1](module-contract-reconciliation-v1.md).

That companion is **PROPOSED ENGINEERING CONTRACT**, not Owner-approved strategy policy. It clarifies that B1 supplies account/symbol/broker-time/schedule/ownership facts, while B5 applies session/spread/margin guards and B6 performs trade execution. Its open engineering questions remain unresolved and no source implementation is authorized by the document.

The source findings are tied to the baseline blob SHAs recorded in the companion. Any later source change requires a fresh exact-HEAD inspection before the matrix statuses are updated.
