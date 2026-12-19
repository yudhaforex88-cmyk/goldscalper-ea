# ADR-002-A01 — Decision ownership, timing, and shared contracts

**Status:** Proposed amendment; not effective until strategy-owner approval and incorporation into ADR-002.  
**Date:** 2026-12-19  
**Findings:** L-01, L-02, L-10, L-11, L-12

## Purpose and evidence boundary

This amendment addresses contract gaps visible in ADR-002 §§2–4 and the current `Types.mqh`. The current shared types contain Zone, Signal, GateDecision and related types, but no SignalContext, Basket aggregate, entry-attempt record, or structured GateDecision reason. Existing Signal has `bar_time`; its exact temporal meaning is not defined. Existing ExitReason includes `EXIT_ZONE_INVALID` and `EXIT_NEWS_TIGHTEN`, despite the strategy text saying invalidation cancels pending orders and existing positions continue, while news tightening modifies protection.

The design below is a proposal for deterministic ownership. It does not supply missing strategy formulas or numeric values.

## A01.1 Signal context and planning boundary

- `SignalBuilder` owns signal eligibility and signal-level rejection only. It consumes a read-only `SignalContext` snapshot assembled from already-owned outputs: zone identity/status/geometry, mode snapshot, M30 score and components, M5 pattern/structure, ATR values, and relevant bar identities.
- `SignalBuilder` must not calculate or own SL, TP, RR, lot, margin, basket state, or order outcomes.
- `TradePlanner` is proposed as a pure planning component. It receives the accepted signal plus read-only market/zone/basket context and returns a `TradePlan` containing entry reference, SL/TP references, RR, and the planned OP structure. It does not approve risk or send orders.
- The exact SL/TP/RR formulas remain governed by ADR-002 and the OPEN decision register. Until those formulas are owner-approved, TradePlanner's interface is specified but those calculations are not implementation-ready.
- `RiskGate` owns exposure approval and lot/margin validation. `BasketManager` owns basket lifecycle. `OrderExecutor` owns broker requests and validates the approved request fingerprint.

Proposed data flow: `SignalBuilder(SignalContext) -> Signal`; `TradePlanner(Signal, PlanContext) -> TradePlan`; `RiskGate(TradePlan, GuardSnapshot) -> GateDecision`; `BasketManager` creates the basket only after approval; `OrderExecutor` executes the request.

## A01.2 Signal versus entry attempt

The current single rejection-reason field cannot safely represent both signal eligibility and later gate/entry outcomes.

- `signals` is append-only and records one signal evaluation with its signal-level decision and `signal_reject_reason`.
- `entry_attempts` is append-only and records each attempt to turn an accepted signal into exposure, including gate rejection, request rejection, expiry, and successful basket creation.
- A signal may have zero, one, or multiple entry attempts; each attempt references exactly one `signal_id`.
- Do not overwrite the original signal's decision/reason when a later entry attempt fails.
- The authoritative owner of signal rejection is SignalBuilder; the authoritative owner of entry/gate rejection is RiskGate for gate outcomes and the execution boundary for broker/request outcomes. A normalized CSV reason is a serialization, not a second decision owner.

## A01.3 T5 and bar identity

Proposed deterministic convention, subject to owner approval:

- `Signal.bar_time` means the opening timestamp of the M5 bar that has just closed and produced the signal (the processed bar, index 1).
- The first eligible T5 evaluation occurs on the first tick of the next M5 bar.
- A signal is valid only while the current M5 bar opening timestamp equals `Signal.bar_time + PeriodSeconds(PERIOD_M5)`.
- The signal expires when that current bar closes; it must not be carried into the following M5 bar.
- T5 is a tick-time opportunity, not a second bar-close event. Entry may be retried on ticks within the validity bar only if the retry policy is explicitly retained; the original ADR text currently implies retry-until-expiry.
- Store both processed-bar time and evaluation tick time in telemetry. Do not overload a field called `bar_time` with tick time.

## A01.4 CSV reason mapping

Define explicit, versioned mappings from each MQL5 enum value to its exact CSV token. Never serialize enum ordinal or rely on compiler enum names. Mapping tables must be exhaustive and tests must fail for an unmapped enum. Keep `NO_PATTERN` (no qualifying pattern within an active window) distinct from `WINDOW_EXPIRED` (window ended without a qualifying pattern). Preserve the difference between signal rejection, entry gate rejection, pending cancellation, and broker execution result.

## A01.5 Shared-type contract proposal

Required conceptual fields (exact MQL5 types are implementation detail, not new strategy rules):

- `Zone`: stable id, symbol/timeframe, pivot identity, low/high geometry, status, touch count, created/updated bar times, invalidation/lock metadata.
- `Signal`: stable id, zone id, processed M5 bar time, mode and mode-at-window-open, direction, score profile/components, pattern, signal decision and signal rejection reason.
- `SignalContext`: immutable input snapshot with source bar identities and provenance.
- `TradePlan`: signal id, planned entry, SL/TP references, RR result, and OP plan; formulas remain OPEN where not approved.
- `GateDecision`: approval, guard bitmask/first guard, structured rejection reason, lot/risk/margin outputs, request fingerprint.
- `Basket`: basket id, signal id, zone/mode snapshots, aggregate lifecycle and per-OP state.
- `EntryAttempt`: attempt id, signal id, timestamp/bar, stage, result, and reason.
- `ExitReason` and `ModifyReason` must be separate taxonomies.

## L-01/L-02/L-10/L-11/L-12 disposition

- L-01: proposed separation of signal context, pure planning, risk approval, and execution. Formula values remain OPEN.
- L-02: proposed separate append-only signal and entry-attempt records.
- L-10: proposed explicit bar-time convention above; requires owner approval because current prose leaves retry/tick semantics ambiguous.
- L-11: explicit mapping contract proposed; token inventory must be reconciled against final enums before implementation.
- L-12: current `Types.mqh` is incomplete against the proposed contract; exact fields must be approved and then implemented in the code phase.

## Acceptance tests

1. SignalBuilder cannot access or mutate Basket, RiskGate, or OrderExecutor state.
2. A gate rejection creates an entry_attempt and does not mutate the original signals row.
3. A signal generated from a closed M5 bar is valid only in the immediately following M5 bar under the approved T5 convention.
4. Every enum value maps to exactly one stable CSV token; unknown values fail closed for logging validation, not trading.
5. Shared type declarations compile in MetaEditor after implementation; this document alone is not compile evidence.
