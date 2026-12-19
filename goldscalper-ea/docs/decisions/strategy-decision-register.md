# Strategy Decision Register — GoldScalper EA

**Status:** Non-normative register. No proposal below is an approved default.  
**Authority:** Strategy owner; approved values become normative only after incorporation into ADR-002.

## Status vocabulary

- **OPEN:** no owner decision; no implementation default permitted.
- **PROPOSED:** candidate has been documented but not approved.
- **APPROVED:** owner has explicitly approved the decision; ADR-002 incorporation still required.
- **INCORPORATED:** approved decision is present in a specific ADR-002 section and history entry.

| ID | Decision required | Affected area | Source / impact | Status |
|---|---|---|---|---|
| G-01 | ATR timeframe and period for each use (H1/M5 and any other consumer) | Zone, structure, SL/OP distance | L/O audit; parameters and constants | OPEN |
| G-02 | Day rollover timezone and exact boundary | Clock, daily equity, counters, DAILY_LOCK reset | ADR-002 T1, B1 | OPEN |
| G-03 | Zone thickness/geometry formula and pivot edge convention | ZoneEngine, predicates, touch/break | ADR-002 §5.1; L-06 | OPEN |
| G-04 | TP1/TP2/TP3, BE trigger, R definition, basket aggregation and TP priority | TradePlanner, ExitManager, evaluation | ADR-002 §§5.4, 8; L-01/L-09 | OPEN |
| G-05 | M30 score components, weights, normalization and profile-specific calculation | ScoreM30, SignalBuilder | ADR-002 §§5.3, 8 | OPEN |
| G-06 | Session schedule, broker timezone/DST, spread threshold, margin threshold and exact units | SessionFilter, SpreadFilter, RiskGate | ADR-002 §5.5; L-07/L-13 | OPEN |
| G-07 | request_hash canonical fields and OP1 deviation/slippage policy | RiskGate, OrderExecutor | ADR-002 §3.1; D-02/D-03 | OPEN |
| G-08 | Meaning, unit, source and lifecycle of tolerance_used; alternatively remove it before schema freeze | CSV schema | ADR-002 §7.3 | OPEN |
| G-09 | Equity peak treatment of deposits, withdrawals, credits and balance adjustments | EquityGuard, DD | ADR-002 §6; L-05 | OPEN |
| G-10 | Zone touch/counter retention when zone exits/re-enters top-four ranking or is removed | ZoneEngine | ADR-002 §5.1; L-04 | OPEN |
| G-11 | Exact 12-H1-bar lock semantics for INVALID zones, including start bar and expiry boundary | ZoneEngine, ModeSwitch | ADR-002 §5.1; L-03/L-06 | OPEN |
| G-12 | Evaluation unit for “trade”: OP, basket, or both; corresponding sample-count convention | CSV, metrics, holdout | ADR-002 §8.2; O-series | OPEN |

## Governance rules

1. No code, test fixture, parameter file, or documentation summary may choose an implicit default for an OPEN item.
2. A decision record must include owner, exact decision text, date, rationale, evidence, affected ADR sections, and migration/test requirements when approved.
3. APPROVED does not mean INCORPORATED. Only set INCORPORATED after ADR-002 contains the normative decision and a dated history entry.
4. Rejected proposals remain traceable with status and rationale; do not delete their history.
5. An audit recommendation is not an owner decision.
6. If two sources conflict, pause implementation and reconcile ADR-002 before changing code.
