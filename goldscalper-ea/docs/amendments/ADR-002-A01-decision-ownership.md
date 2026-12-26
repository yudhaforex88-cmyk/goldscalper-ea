# ADR-002-A01 — Decision ownership, signal planning and shared contracts

**Status:** Draft proposal — incomplete; not ready for strategy approval or implementation.  
**Date:** 2026-12-20  
**Findings:** L-01, L-02, L-10, L-11, L-12; AR-01 through AR-05.  
**Evidence labels:** [V] current ADR/source text; [I] engineering interpretation; [U] proposed correction requiring review.

## 1. Purpose and evidence boundary

[V] ADR-002 §5.3 currently places the RR OP1 minimum check in signal formation and names RR_BELOW_MIN. ADR-002 §2 assigns live TP/BE/SL-tightening/flatten decisions to ExitManager. Current shared types contain Zone, Signal, GateDecision, OrderResult, EquityState, AccountProfile and Config, but do not define the full proposed signal/plan/attempt contracts.

[I] L-01/L-02/L-10/L-11/L-12 show that calculation, eligibility, entry-gate and CSV-result responsibilities are not fully separated.

[U] This amendment proposes one owner per decision while preserving Market → Signal → Risk → Trade. It does not set any missing SL/TP/RR formula, numeric threshold, retry behavior or strategy parameter.

## 2. Layer and decision-owner table

| Layer | Component | Sole responsibility | Must not own |
|---|---|---|---|
| Market | PivotReader / ZoneEngine / ModeSwitch / ScoreM30 / StructureM5 / PatternM5 | Publish closed-bar market facts, zone/mode state, score and pattern outputs | Entry gate, lots, order requests |
| Signal | TradePlanner (pure) | Build an initial candidate TradePlan from immutable facts; calculate candidate levels/RR only from approved formulas | Accept/reject signal, risk approval, basket lifecycle, broker calls |
| Signal | SignalBuilder | Own signal eligibility and signal-level rejection; consume candidate TradePlan and apply the approved MinRR threshold at the current signal stage if G-29 is approved | Duplicate level formulas, account-risk gate, broker execution |
| Risk | RiskGate / EquityGuard / filters / LotCalculator | Own exposure approval, guard result, lot and margin validation | Signal-pattern eligibility, exit/protective close rejection |
| Trade | BasketManager | Own basket lifecycle and per-OP orchestration; request open/fill approval | Redefine signal eligibility, calculate duplicate TP/SL formulas |
| Trade | ExitManager | Own live position protection, current SL/TP/BE state and exit/modify decisions | New-entry approval |
| Trade | OrderExecutor | Execute broker open/modify/close requests; validate approved request identity | Strategy decisions, risk policy |
| Cross-cutting | TradeMath (pure helper library; proposed) | Shared deterministic level/price/RR calculation functions used by TradePlanner and ExitManager | State, policy ownership, broker calls |
| Orchestration | EA OnTick / event dispatcher | Call components in ADR-002 T0–T6 order and pass immutable snapshots/results | Duplicate domain decision logic |
| Telemetry | EventLogger / CsvWriter | Append facts and outcomes after decisions | Feed data back into EA decision logic |

### 2.1 MinRR ownership — AR-01

[V] ADR-002 §5.3 step 4 currently makes RR minimum part of signal formation.

[U] Proposed interpretation: TradePlanner returns a candidate TradePlan with candidate_rr; SignalBuilder remains the sole owner of the eligibility comparison against MinRR and emits RR_BELOW_MIN as a signal rejection. TradePlanner computes but does not accept/reject. This preserves the current ADR's signal-stage placement while removing the calculation/decision overlap.

G-29 remains OPEN. If the strategy owner chooses entry-stage filtering instead, the CSV denominator and G2 signal-evaluation protocol must be revised before B4.

### 2.2 TradePlanner versus ExitManager — AR-02

[U] TradePlanner produces the initial plan used for signal validation and risk sizing. ExitManager is the sole owner of live TP/SL/BE values and all live changes after basket creation. Shared deterministic arithmetic belongs in TradeMath so initial planning and live recalculation do not implement separate copies of the same formula.

The TradeMath function inputs/outputs must be pure and versioned. Strategy formulas remain G-04 OPEN. The owner of the live value/state remains ExitManager; TradePlanner does not mutate an active basket.

## 3. Proposed call and dependency tables — AR-03

### 3.1 Event orchestration

| Event | Orchestrator action | Component calls / result |
|---|---|---|
| T2 close H1 | EA event dispatcher | PivotReader → ZoneEngine → ModeSwitch; publish immutable Zone/Mode snapshot |
| T3 close M30 | EA event dispatcher | ScoreM30; cache score by zone and closed bar |
| T4 close M5 | EA event dispatcher | StructureM5 → PatternM5 → build SignalContext → TradePlanner; pass immutable candidate TradePlan to SignalBuilder; output Signal + candidate TradePlan |
| T5 eligible tick | EA event dispatcher | BasketManager receives accepted signal/plan → RiskGate approval → BasketManager creates basket → OrderExecutor opens OP1 |
| T6 each tick | EA event dispatcher | BasketManager cancellation phase → ExitManager → BasketManager fill requests via RiskGate → OrderExecutor |

The dispatcher owns ordering only. Domain decisions remain in their named component.

### 3.2 Allowed dependencies

| Component | May call/read | Must not call |
|---|---|---|
| SignalContextBuilder | Market snapshot, ZoneEngine read, ModeSwitch read, ScoreM30 read, PatternM5/StructureM5 read | RiskGate, BasketManager mutators, OrderExecutor |
| TradePlanner | TradeMath; immutable SignalContext and approved strategy inputs passed as arguments | RiskGate, BasketManager state mutators, OrderExecutor, files/CSV |
| SignalBuilder | ModeSwitch read, ScoreM30, PatternM5, ZoneEngine read, immutable TradePlan input | TradePlanner invocation (orchestration calls it separately), RiskGate, BasketManager, ExitManager, OrderExecutor |
| RiskGate | Filters, EquityGuard, LotCalculator, AccountProfile, ZoneEngine read, immutable guard snapshot | SignalBuilder mutators, ExitManager, Logger |
| BasketManager | RiskGate, OrderExecutor, StructureM5 read, ZoneEngine read, ModeSwitch read | direct CSV access, duplicate risk calculations |
| ExitManager | OrderExecutor, TradeMath, StructureM5 read, ZoneEngine read, NewsFilter, SessionFilter, EquityGuard | SignalBuilder, RiskGate entry path, CSV writer |
| OrderExecutor | Core / broker abstraction only | Strategy modules and telemetry |
| EventLogger | CsvWriter only | Any decision-making module |
| EA event dispatcher | Calls components in the event table and forwards returned values | Own calculations for strategy eligibility/risk/exit |

This table is a proposed source for a future machine-readable dependency manifest. Until that manifest is approved and generated, the existing ADR-002 §3.1 table remains the current normative dependency contract.

## 4. Signal, TradePlan and entry-attempt records

### 4.1 Signal and TradePlan

Signal is immutable after the T4 decision. It records signal_id, zone_id, processed_m5_bar_time, mode_at_evaluation, direction, score profile/components, pattern, signal decision and signal_reject_reason.

TradePlan is a separate immutable candidate record linked to signal_id. It records plan version, reference prices, candidate SL/TP levels, candidate RR, and OP plan. Numeric formulas remain OPEN under G-04. A rejected signal can retain the candidate plan for diagnostic telemetry where safe, but a missing/unapproved formula must not be filled with an invented value.

### 4.2 Append-only entry_attempts — AR-04

signals records only the signal-stage decision. entry_attempts records each consequential attempt to turn an accepted signal or pending OP into exposure. It must not overwrite the original signal record.

| Field | Meaning |
|---|---|
| attempt_id | Unique immutable decision-attempt identifier |
| signal_id | Source signal |
| basket_id | Null for OP1 before basket creation; required once an OP belongs to a basket |
| op_index | 1, 2 or 3; null only before an OP exists |
| attempt_kind | OP1_MARKET_OPEN, PENDING_FILL, or another explicitly versioned action |
| attempt_time / bar_time | Tick timestamp and associated bar identity |
| stage | PLANNING, RISK_GATE, BROKER_REQUEST, FILL_CHECK |
| result | APPROVED, REJECTED, DEFERRED, SKIPPED, FILLED, PARTIAL, BROKER_REJECTED, EXPIRED |
| reason_token | Token from the relevant versioned reason taxonomy |
| guard_mask / request_hash | Snapshot and request identity when applicable |

[U] Record one row per consequential decision/transition, not every tick that rechecks an unchanged condition. A retry that changes the decision context gets a new attempt row linked to the prior attempt. Retry interval and terminal skip/reject policy remain OPEN under G-15/G-20.

## 5. T5 bar identity and timing — L-10

[U] Proposed convention, pending G-15:
- Signal.processed_m5_bar_time is the opening timestamp of the M5 bar that has just closed (bar index 1).
- First eligible T5 evaluation is on the first tick of the following M5 bar.
- Store both processed bar time and evaluation tick time.
- Validity, expiry and market/session gap behavior are not inferred from timestamp equality alone; G-15 must decide the retry and gap rules.
- The prior condition now_bar_time == signal.bar_time + PeriodSeconds(M5) is not sufficient by itself for session/weekend gaps and remains only a candidate condition, not a final rule.

## 6. CSV reason-token inventory — L-11 / AR-05

The mapping below is a proposed explicit serialization table. CSV stores the token, never the numeric enum ordinal or compiler symbol name.

| Current MQL5 enum value | Proposed stable token | Record family | Notes |
|---|---|---|---|
| REJECT_NONE | empty / ACCEPTED outcome | signals | Not a rejection |
| NO_ZONE | NO_ZONE | signals | Signal-stage |
| REJECT_ZONE_INVALID | ZONE_INVALID | signals | Signal-stage |
| MODE_NONE_REASON | MODE_NONE | signals | Signal-stage |
| SCORE_BELOW | SCORE_BELOW | signals | Signal-stage |
| NO_PATTERN | NO_PATTERN | signals | Signal-stage |
| WINDOW_EXPIRED | WINDOW_EXPIRED | signals | Window ended without qualifying pattern |
| CONFLICT_FARTHER_ZONE | CONFLICT_FARTHER_ZONE | signals | Signal-stage |
| BASKET_ACTIVE_REASON | BASKET_ACTIVE | signals | Signal eligibility under current ADR |
| OPPOSITE_BASKET | OPPOSITE_BASKET | signals | Signal eligibility under current ADR |
| REENTRY_COOLDOWN | REENTRY_COOLDOWN | signals | Signal eligibility under current ADR |
| REENTRY_LIMIT_ZONE | REENTRY_LIMIT_ZONE | signals | Signal eligibility under current ADR |
| REENTRY_LIMIT_DAY | REENTRY_LIMIT_DAY | signals | Signal eligibility under current ADR |
| RR_BELOW_MIN | RR_BELOW_MIN | signals | G-29 must confirm stage/owner |
| SIGNAL_EXPIRED | SIGNAL_EXPIRED | entry_attempts | Not a signal-stage rejection |
| LOT_BELOW_MIN | LOT_BELOW_MIN | entry_attempts | Risk/entry-stage result |
| REJECT_GUARD_DAILY_LOCK | GUARD_DAILY_LOCK | entry_attempts | Risk/entry-stage result |
| REJECT_GUARD_FRIDAY_CLOSE | GUARD_FRIDAY_CLOSE | entry_attempts | Risk/entry-stage result |
| REJECT_GUARD_NEWS_BLOCK | GUARD_NEWS_BLOCK | entry_attempts | Risk/entry-stage result |
| REJECT_GUARD_SESSION_OFF | GUARD_SESSION_OFF | entry_attempts | Risk/entry-stage result |
| REJECT_GUARD_SPREAD_WIDE | GUARD_SPREAD_WIDE | entry_attempts | Risk/entry-stage result |
| REJECT_GUARD_MARGIN_LOW | GUARD_MARGIN_LOW | entry_attempts | Risk/entry-stage result |

New proposed categories not represented in current enum:
- Window cancellation reason (zone invalid, mode changed, zone replaced) — token inventory OPEN pending final A02 lifecycle.
- Zone touch eligibility block — token and signal-record treatment OPEN pending G-16/G-17.
- Pending cancellation, modify and exit reasons — separate taxonomies in A03; not signal rejects.

G-29 and the proposed schema major transition in A06 must be resolved before these family assignments become normative. No CSV schema migration is performed by this amendment alone.

## 7. Shared type requirements — L-12

Conceptual contracts required before B4/B6:
- SignalContext: immutable snapshot of zone/mode/score/pattern/structure/ATR/bar identities.
- TradePlan: pure initial candidate levels/RR plus provenance and plan version.
- EntryAttempt: fields in §4.2.
- Basket: aggregate id/state and zone/mode/risk snapshots.
- Per-OP record: OP state, requested/filled/remaining volume, pending identity, fill/close/cancel reasons and times.
- GateDecision: approval, guard mask, structured reason, lot/risk/margin values and request identity.
- Separate SignalRejectReason, EntryRejectReason, PendingCancelReason, ExitReason and ModifyReason.

Exact MQL5 field types and enum names are an implementation task after contracts and owner decisions are approved.

## 8. Traceability and acceptance

| Finding | Disposition |
|---|---|
| L-01 | Proposed pure planning vs signal eligibility boundary; formulas OPEN |
| L-02 | Separate append-only signals and entry_attempts |
| L-10 | Separate processed bar time and evaluation tick; retry/gap behavior OPEN |
| L-11 | Explicit enum-to-token inventory; new tokens and schema major OPEN |
| L-12 | Shared type contract listed; exact implementation deferred |
| AR-01 | G-29: owner/stage for MinRR |
| AR-02 | G-30: shared formulas and ExitManager live-value ownership |
| AR-03 | Proposed owner/dependency/call tables and event orchestrator |
| AR-04 | Per-OP/basket entry_attempt keys; retry policy OPEN |
| AR-05 | Proposed token inventory; new reason taxonomy and A06 approval required |

Acceptance tests: verify no component owns another component's decisions; test that rejected signals are immutable after later gate outcomes; validate per-OP entry_attempt identity; exhaustive enum/token tests; verify the T5 event trace using the owner-approved G-15 policy. A01 remains a draft until these tests and G-29/G-30 are resolved.