# ADR-002-A04 — Risk drawdown ownership and Friday guard separation

**Status:** Proposed amendment; unresolved thresholds and timing remain OPEN.  
**Date:** 2026-12-20  
**Findings:** L-05, L-07; RS-01, TS-07.

## Evidence boundary

[V] ADR-002 §6.1 points to a DD table in parameters.md, while that document points back to ADR-002. The current constants file does not contain a fully approved DD threshold/hysteresis table.

[V] ADR-002 §5.5 combines a Friday entry block after 19:00 GMT with flattening 60 minutes before broker market close under one FRIDAY_CLOSE guard.

## A04.1 Single normative owner for DD policy

Proposed source-of-truth rule:
- ADR-002 §6 owns all DD tier thresholds, multiplier mapping, comparison boundaries, hysteresis, peak-equity treatment and daily equity treatment.
- parameters.md may summarize and link to ADR-002 §6; it must not define a second table.
- Constants.mqh mirrors owner-approved values and is checked against the ADR; it is not the authority.
- A constants fingerprint produced while any behavior-affecting constant is OPEN must be marked PROVISIONAL and ineligible for optimization selection or cross-run pooling.

The actual DD tier boundaries, multiplier/hysteresis behavior and meaning of the existing “1%” text remain OPEN under G-13. The fact that 100/75/50/25% multipliers are named does not reveal the missing DD boundaries.

## A04.2 Friday entry block versus flatten

Proposed separate conditions, both derived from one immutable session/tick snapshot:

1. FRIDAY_ENTRY_BLOCK: blocks new OP1 entry and pending fills after the current ADR's 19:00 GMT boundary.
2. FRIDAY_FLATTEN: initiates the current ADR's all-position close rule at the current ADR's 60-minute-before-broker-close offset.

Pending cancellation time must be explicit: the current ADR says Friday close cancels pending, but A04's split into separate conditions must not accidentally leave pending OPs alive between 19:00 GMT and flatten. The exact pending-cancel event/time remains OPEN under G-21 until owner approval. The 60-minute offset is not silently made configurable; G-21 determines whether it remains a locked constant and how the broker close timestamp is sourced.

The flatten evaluator consumes broker/symbol session close time and cannot infer it from a generic fixed GMT timestamp. Entry blocking cannot block close/modify.

## A04.3 Daily flatten loss basis

[V] ADR-002 currently says DAILY_LOCK closes losing OPs and allows profitable OPs to continue. It does not define the P/L basis for deciding that an OP is losing.

[U] The comparison basis must be specified explicitly (including costs and floating P/L treatment) under G-21 before implementation. Do not infer a per-OP threshold or use an undocumented broker/account calculation.

## A04.4 Equity and cash-flow adjustments

G-09 is expanded to cover both lifetime peak equity and day-start equity. Deposits, withdrawals, credits, balance corrections and transfers must not silently be interpreted as trading performance. Exact adjustment policy and comparison boundary remain owner decisions.

## L-05/L-07 disposition

- L-05: single normative owner proposed; threshold table and hysteresis remain OPEN (G-13).
- L-07: entry-block and flatten conditions separated; pending cancellation time, offset status, broker-close source and losing-OP basis remain OPEN (G-21).
- RS-01/RS-03: explicit register entry G-13 and expanded G-09.
- TS-07: Friday pending cancellation and daily-flatten P/L basis require G-21.

Acceptance tests must prove one snapshot yields consistent entry and exit guard decisions, no entry guard blocks a protective close, and no unapproved DD multiplier is selected.