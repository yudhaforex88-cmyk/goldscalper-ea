# ADR-002-A03 — Basket, per-OP execution, and exit/modify semantics

**Status:** Proposed amendment; not effective until strategy-owner approval and incorporation into ADR-002.  
**Date:** 2026-12-19  
**Findings:** L-08, L-09, L-13

## Evidence boundary

ADR-002 §5.2 says invalidating a zone cancels pending orders while opened OPs continue under SL/TP/BE. §5.5 says news tightening modifies SL. Yet current `ExitReason` contains `EXIT_ZONE_INVALID` and `EXIT_NEWS_TIGHTEN`. §5.4 expresses the basket as a mostly linear state sequence, which cannot fully represent OP2/OP3 independently filled, skipped, cancelled, or closed.

## A03.1 Exit versus modify

Use disjoint taxonomies:

- `ExitReason`: actual close trigger/result, such as SL, TP, BE, daily flatten, Friday flatten, broker/manual close.
- `ModifyReason`: protective or administrative modification, such as news tightening, BE movement, trailing/protective SL update.
- Zone invalidation is a pending-cancellation cause, not an exit reason for already-open positions, unless a future owner-approved rule explicitly changes that behavior.
- Remove `EXIT_ZONE_INVALID` and `EXIT_NEWS_TIGHTEN` from the exit taxonomy when the implementation is amended. Preserve historical CSV tokens through schema/version mapping rather than silently reinterpreting old rows.

## A03.2 Per-OP state model

Each OP has its own lifecycle: `NOT_PLANNED`, `PENDING`, `FILL_REQUESTED`, `OPEN`, `CANCELLED`, `SKIPPED`, `CLOSED`, `REJECTED`. Basket-level state is an aggregate, not a substitute for per-OP status. Track terminal reason and event time per OP.

Basket-level flags are orthogonal: `active`, `daily_lock_seen`, `friday_flatten_due`, `news_tighten_applied`, `shared_sl_active`, `cooldown_started`. The aggregate basket state must be derived deterministically from OP states and basket flags; no OP state may be overwritten merely because another OP fills or closes.

## A03.3 Fill/cancel/skip precedence

For each tick, preserve ADR-002 ordering: cancel pending first, evaluate protective exits/modifications, then attempt eligible fills through RiskGate. If cancellation and fill eligibility occur on the same tick, cancellation wins.

| Event | OP pending behavior | Open OP behavior | Required telemetry |
|---|---|---|---|
| Zone INVALID | cancel all unfilled OPs in zone | continue to SL/TP/BE | cancel reason ZONE_INVALID |
| News window starts | cancel pending as ADR-002 currently specifies | apply approved protective modification only | cancel and modify events separately |
| DAILY_LOCK | cancel pending | apply the ADR-002 daily flatten rule | per-OP flatten outcome |
| Friday flatten time | cancel pending | close all per ADR-002 | per-OP close result |
| SPREAD_WIDE | retain pending; defer fill per ADR-002 | continue management | deferred fill attempt |
| MARGIN_LOW | retain pending but skip current fill attempt per ADR-002; do not silently convert to filled | continue management | one recorded skip/defer result per defined attempt policy |
| Broker rejection | retain/retry/cancel only per an explicit retry policy | no state mutation to OPEN | retcode and request identity |

The distinction between “skip this tick” and terminal `SKIPPED` must be specified. ADR-002 currently says “lewati, catat fill_reason (sekali per pending)”; this implies a one-time terminal decision but needs owner confirmation before encoding.

## A03.4 Basket invariants

- A basket may have zero, one, two, or three filled OPs; it is not required to advance linearly OP1 -> OP2 -> OP3.
- One OP may close while another remains open; basket remains active while any OP is open or any permitted pending OP remains.
- Shared SL changes apply only to currently open OPs and must be monotonic toward protection.
- A basket is CLOSED only when no OP remains open and no pending OP remains.
- Cooldown begins at the owner-approved terminal basket event; the current ADR does not define whether this is last OP close, all pending cancellation, or another event. Keep OPEN.
- Basket TP aggregation and per-OP TP semantics remain OPEN wherever formulas are absent.

## L-08/L-09/L-13 disposition

- L-08: remove zone invalidation and news tightening from exit reasons; classify as cancel and modify events respectively.
- L-09: replace a purely linear basket representation with per-OP state plus aggregate basket lifecycle.
- L-13: preserve current spread/margin/news behavior as written, but require explicit state outcome and retry semantics before coding.

## Acceptance tests

1. Zone invalidation cancels pending OPs but does not close existing OPs.
2. News tightening emits a modify event and never a close event by itself.
3. OP2 may be skipped while OP1 and OP3 have independent valid states.
4. A partial basket remains active until all open and pending OPs reach terminal states.
5. Cancellation precedes fill on a shared tick.
6. Spread and margin outcomes cannot produce an unrecorded fill or silently change pending state.
