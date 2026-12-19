# ADR-002-A03 — Basket and per-OP execution semantics

**Status:** Draft proposal — incomplete; terminal event and retry behavior require owner decisions.  
**Date:** 2026-12-20  
**Findings:** L-08, L-09, L-13; TS-03, TS-04, TS-06.  
**Evidence labels:** [V] current ADR text; [I] risk trace; [U] proposed correction.

## 1. Evidence boundary

[V] ADR-002 §5.2 states that zone invalidation cancels pending orders while already-open OPs continue under SL/TP/BE. ADR-002 §5.5 says news tightening tightens protection, which is a modify action, not a close.

[I] A linear OP1→OP2→OP3 basket state cannot represent partial fills, per-OP skip/rejection, partial closes, or terminal basket events while virtual pending OPs remain.

## 2. Exit versus modify versus pending cancellation — L-08

Keep separate reason families:
- ExitReason: actual position close trigger/outcome (SL, TP, BE, flatten, manual/broker close).
- ModifyReason: protective or administrative change (BE move, news tightening, protective SL update).
- PendingCancelReason: cancellation of an unfilled virtual OP (zone invalidation, news start, daily/Friday guard, session end, or another owner-approved cause).

Zone invalidation alone is a pending-cancellation reason; it does not close an already-open OP under the current ADR. News tightening is a modify reason; it is not an exit reason.

## 3. Per-OP lifecycle — L-09 / TS-04

Proposed lifecycle states:
NOT_PLANNED, PENDING, FILL_REQUESTED, PARTIALLY_FILLED, OPEN, PARTIALLY_CLOSED, CANCELLED, SKIPPED, CLOSED, REJECTED.

Required per-OP fields:
- op_index;
- requested_volume, filled_volume, remaining_volume, closed_volume;
- request/fill/partial-fill/close timestamps and prices;
- current state and terminal reason;
- pending identity and linked entry_attempt IDs.

A partial fill must not be represented as OPEN at the requested volume. A partial close must not be represented as fully CLOSED. Exact broker partial-fill handling, retry and remainder policy is G-20 OPEN.

## 4. Basket lifecycle and aggregation

Proposed aggregate states: IDLE, ACTIVE, TERMINATING, CLOSED.

Basket flags may include daily_lock_seen, friday_flatten_due, news_tighten_applied, shared_sl_active and cooldown_started, but transitions must be driven by explicit events.

A basket enters TERMINATING when an owner-defined terminal event occurs. It becomes CLOSED only after all open OP volume is closed and all pending OP states are terminal. This avoids "basket CLOSED while pending still exists" and "basket remains open with a live pending after the shared SL has ended".

**What event terminates the basket and what happens to pending OPs on that event is OPEN (G-19).** Do not infer pending cancellation from the proposed aggregate states. The prior A03.4 statement "basket CLOSED only when no OP remains open and no pending OP remains" must be read with this TERMINATING intermediate state; it does not determine which event cancels pending OPs.

## 5. Terminal-event matrix — TS-03

| Event | Existing open OPs | Unfilled OP2/OP3 pending | Basket state | Decision |
|---|---|---|---|---|
| Shared SL hit | Close result follows SL execution | OPEN | TERMINATING pending owner rule | G-19 |
| Full basket TP reached | Close result follows TP execution | OPEN | TERMINATING pending owner rule | G-19 |
| BE closes all remaining OPs | Close result follows BE execution | OPEN | TERMINATING pending owner rule | G-19 |
| DAILY_LOCK flatten | Follow current ADR daily flatten rule | ADR says cancel pending; exact OP-level outcomes follow A04/A03 | TERMINATING | G-19/G-21 |
| Friday flatten | Follow current ADR Friday close rule | Pending cancellation time must be reconciled with G-21 | TERMINATING | G-19/G-21 |
| Zone INVALID | Continue to SL/TP/BE under ADR | Cancel pending in the zone | ACTIVE if open OP remains | Current ADR behavior |
| News starts | Existing OP remains and protective modification may apply | Cancel pending under current ADR | ACTIVE if open OP remains | Current ADR behavior |

The terminal rows marked OPEN must be decided before B6. A shared SL must never coexist with newly filled pending exposure after the owner-defined basket terminal event.

## 6. Fill, defer, skip and broker rejection — L-13 / TS-06

| Event | Existing ADR language | Unresolved state semantics |
|---|---|---|
| SPREAD_WIDE at fill check | defer; try next tick | Whether each later tick is a retry, timeout, or terminal skip — G-20 |
| MARGIN_LOW at fill check | skip and record fill_reason once per pending | Whether pending becomes terminal SKIPPED or remains eligible — G-20 |
| Broker rejection | no complete explicit policy | retry/cancel/terminal REJECTED and retry count — G-20 |
| Partial fill | not specified | requested/filled/remaining volume and continuation/cancel behavior — G-20 |

A row must be recorded for each consequential decision, not every unchanged tick; see A01 §4.2. A retry that changes context receives a linked new attempt record.

## 7. Cooldown

ADR-002 states a six-bar M5 re-entry wait but does not establish the precise start event if OPs/pending finish at different times. The start event remains OPEN under G-19. Do not start cooldown from OP1 close if other OPs remain active unless owner approval states so.

## 8. Acceptance and traceability

| Finding | Disposition |
|---|---|
| L-08 | Separate exit, modify and pending-cancel reasons |
| L-09 | Per-OP lifecycle and aggregate basket state proposed |
| L-13 | Explicit spread/margin/news event families; retry semantics G-20 OPEN |
| TS-03 | Terminal pending behavior G-19 OPEN |
| TS-04 | Partial fill/close fields proposed; policy G-20 OPEN |
| TS-06 | Defer vs terminal skip and cooldown origin G-19/G-20 OPEN |

Acceptance tests must cover partial fill, partial close, OP2 skipped/OP3 filled, basket terminal event with pending OPs, broker rejection, retry, cancellation-before-fill, and cooldown start. A03 is not ready for implementation until G-19/G-20 are resolved and each terminal event has a single outcome.