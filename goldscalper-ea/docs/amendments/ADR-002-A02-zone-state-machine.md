# ADR-002-A02 — Zone state and confirmation-window lifecycle

**Status:** Draft proposal — incomplete; not ready for strategy approval or implementation.  
**Date:** 2026-12-20  
**Findings:** L-03, L-04, L-06; TS-01, TS-02, TS-08.  
**Evidence labels:** [V] current ADR rule; [I] consequence analysis; [U] proposed correction.

## 1. Evidence boundary

[V] ADR-002 §5.1 says zones move forward only, a UTUH zone can become TERTEMBUS, and a zone that returns into the zone or to the opposite side becomes INVALID. It says Bounce is not permitted when touches exceed 2 and the zone is evaluated only at H1 close.

[V] ADR-002 §5.3 says an M30 score pass opens a 12-bar M5 confirmation window.

[I] The current wording does not define support/resistance direction, breakout side, distance ranking, whether the pivot-creation bar counts as a touch, or which M5 bar is count 1.

## 2. Confirmation-window identity and lifecycle — L-03 / TS-01

[U] Each window must be bound to:
(zone_id, mode_at_open, h1_state_version, opening_m30_bar_time, first_m5_bar_time).

Rules proposed:
- At most one active window per zone.
- A window is opened only by a qualifying M30 close for the current eligible zone/mode.
- Cancel it when the zone becomes INVALID, the zone is removed/replaced, or the current mode differs from mode_at_open.
- A later M30 close must not silently extend or reopen an active window.
- Record a window cancellation reason distinct from WINDOW_EXPIRED.
- Window count and expiry must be based on completed M5 bars, not ticks.

**Count boundary remains OPEN (G-14).** The audit's counterexample:
- M30 closes at 10:30:00.
- On first tick of M5 bar [10:30, 10:35), T3 opens a window and T4 processes the just-closed bar [10:25, 10:30).
- If the contemporaneous bar is count 1 under one convention, the twelfth bar and expiry occur earlier than if the next completed M5 bar is count 1.
- A pattern on [11:25,11:30) is accepted under one interpretation and expired under the other.

No bar-count convention is selected here. B4 is blocked until G-14 is decided and an example table with exact timestamps is incorporated.

## 3. Touch counter — L-04 / G-17

[U] Proposed storage semantics: retain the uncapped number of qualifying touches for the lifetime of one zone instance. Bounce eligibility is false after touch count exceeds 2, consistent with the current ADR text. Do not cap the stored value at 2, because that loses the distinction between exactly two and three-or-more.

Open details:
- exact overlap/close predicate for a touch;
- whether the pivot-creation H1 bar counts (G-17);
- whether counters survive dropping out of and re-entering the top-four rank (G-10);
- relation between touch eligibility and a serialized reject token (A01/A06).

One qualifying touch per H1 bar at most is the proposed de-duplication rule; multiple ticks must not increment the counter repeatedly.

## 4. Geometry vocabulary

For a frozen zone [low, high] and buffer b, proposed close classes are:
- INSIDE: close within zone bounds;
- NEAR_OUTSIDE_ORIGIN: outside the bound on the approach/origin side but within the approved buffer;
- NEAR_OUTSIDE_BREAKOUT: outside the bound on the breakout side but within the approved buffer;
- FAR_OUTSIDE_ORIGIN: beyond the buffer on the approach/origin side;
- FAR_OUTSIDE_BREAKOUT: beyond the buffer on the breakout side;
- CROSSED_THROUGH: close has crossed the full zone to the opposite side under the approved directional rule.

[U] This vocabulary does not define numerical buffer, zone thickness, or which side is origin/breakout/invalidation. Those remain G-03/G-16 OPEN.

## 5. Exhaustive transition matrix — TS-02

Every state/orientation/close-class combination is listed. A cell marked OPEN is deliberately unresolved, not an implied stay/transition. The owner must decide all OPEN cells in G-16 before B3.

| Current state | Orientation | H1 close class | Proposed next state | Notes |
|---|---|---|---|---|
| UTUH | SUPPORT | INSIDE | OPEN — G-16 | Directional behavior unresolved |
| UTUH | SUPPORT | NEAR_OUTSIDE_ORIGIN | OPEN — G-16 | Directional behavior unresolved |
| UTUH | SUPPORT | NEAR_OUTSIDE_BREAKOUT | OPEN — G-16 | Directional behavior unresolved |
| UTUH | SUPPORT | FAR_OUTSIDE_ORIGIN | OPEN — G-16 | Must not invalidate a successful Bounce by inference |
| UTUH | SUPPORT | FAR_OUTSIDE_BREAKOUT | OPEN — G-16 | Breakout direction unresolved |
| UTUH | SUPPORT | CROSSED_THROUGH | OPEN — G-16 | Full crossing semantics unresolved |
| UTUH | RESISTANCE | INSIDE | OPEN — G-16 | Directional behavior unresolved |
| UTUH | RESISTANCE | NEAR_OUTSIDE_ORIGIN | OPEN — G-16 | Directional behavior unresolved |
| UTUH | RESISTANCE | NEAR_OUTSIDE_BREAKOUT | OPEN — G-16 | Directional behavior unresolved |
| UTUH | RESISTANCE | FAR_OUTSIDE_ORIGIN | OPEN — G-16 | Must not invalidate a successful Bounce by inference |
| UTUH | RESISTANCE | FAR_OUTSIDE_BREAKOUT | OPEN — G-16 | Breakout direction unresolved |
| UTUH | RESISTANCE | CROSSED_THROUGH | OPEN — G-16 | Full crossing semantics unresolved |
| TERTEMBUS | SUPPORT | INSIDE | OPEN — G-16 | Return-to-zone semantics unresolved |
| TERTEMBUS | SUPPORT | NEAR_OUTSIDE_ORIGIN | OPEN — G-16 | Return-side semantics unresolved |
| TERTEMBUS | SUPPORT | NEAR_OUTSIDE_BREAKOUT | OPEN — G-16 | Near-breakout continuation semantics unresolved |
| TERTEMBUS | SUPPORT | FAR_OUTSIDE_ORIGIN | OPEN — G-16 | Opposite-side invalidation semantics unresolved |
| TERTEMBUS | SUPPORT | FAR_OUTSIDE_BREAKOUT | TERTEMBUS | Continuation on approved breakout side |
| TERTEMBUS | SUPPORT | CROSSED_THROUGH | OPEN — G-16 | Full crossing semantics unresolved |
| TERTEMBUS | RESISTANCE | INSIDE | OPEN — G-16 | Return-to-zone semantics unresolved |
| TERTEMBUS | RESISTANCE | NEAR_OUTSIDE_ORIGIN | OPEN — G-16 | Return-side semantics unresolved |
| TERTEMBUS | RESISTANCE | NEAR_OUTSIDE_BREAKOUT | OPEN — G-16 | Near-breakout continuation semantics unresolved |
| TERTEMBUS | RESISTANCE | FAR_OUTSIDE_ORIGIN | OPEN — G-16 | Opposite-side invalidation semantics unresolved |
| TERTEMBUS | RESISTANCE | FAR_OUTSIDE_BREAKOUT | TERTEMBUS | Continuation on approved breakout side |
| TERTEMBUS | RESISTANCE | CROSSED_THROUGH | OPEN — G-16 | Full crossing semantics unresolved |
| INVALID | SUPPORT | INSIDE | INVALID | No reactivation; removal timing G-11 OPEN |
| INVALID | SUPPORT | NEAR_OUTSIDE_ORIGIN | INVALID | No reactivation; removal timing G-11 OPEN |
| INVALID | SUPPORT | NEAR_OUTSIDE_BREAKOUT | INVALID | No reactivation; removal timing G-11 OPEN |
| INVALID | SUPPORT | FAR_OUTSIDE_ORIGIN | INVALID | No reactivation; removal timing G-11 OPEN |
| INVALID | SUPPORT | FAR_OUTSIDE_BREAKOUT | INVALID | No reactivation; removal timing G-11 OPEN |
| INVALID | SUPPORT | CROSSED_THROUGH | INVALID | No reactivation; removal timing G-11 OPEN |
| INVALID | RESISTANCE | INSIDE | INVALID | No reactivation; removal timing G-11 OPEN |
| INVALID | RESISTANCE | NEAR_OUTSIDE_ORIGIN | INVALID | No reactivation; removal timing G-11 OPEN |
| INVALID | RESISTANCE | NEAR_OUTSIDE_BREAKOUT | INVALID | No reactivation; removal timing G-11 OPEN |
| INVALID | RESISTANCE | FAR_OUTSIDE_ORIGIN | INVALID | No reactivation; removal timing G-11 OPEN |
| INVALID | RESISTANCE | FAR_OUTSIDE_BREAKOUT | INVALID | No reactivation; removal timing G-11 OPEN |
| INVALID | RESISTANCE | CROSSED_THROUGH | INVALID | No reactivation; removal timing G-11 OPEN |

The only unconditional state rule retained here is that INVALID never returns to UTUH or TERTEMBUS. A zone remains INVALID until its approved lock/removal policy permits removal; G-11 defines exact lock start/expiry semantics.

**Bounce safety condition:** a successful rejection away from a resistance/support zone must not automatically invalidate that zone merely because the close is on the approach side. Support/resistance orientation and "opposite" interpretation must be resolved explicitly. Current ADR does not supply enough information to choose the correct directional transition.

## 6. Ranking and top-four selection — TS-08

[V] ADR-002 says "4 nearest zones" and "nearest zone wins" for a same-bar conflict.

[U] Ranking requires a single metric and reference snapshot. G-16 must specify:
- reference price (relevant closed-bar price or executable bid/ask snapshot);
- distance to zone midpoint, nearest edge, or another defined measure;
- absolute/normalized units and deterministic tie-breakers;
- whether ranking is recalculated only at T2 and how active-basket/pending zones are retained;
- tie resolution when score is also equal.

Until G-16 is decided, neither top-four membership nor conflict winner is deterministic.

## 7. Dispositions and acceptance

| Finding | Disposition |
|---|---|
| L-03 | Window identity/cancel/no-extension proposed; count boundary G-14 OPEN |
| L-04 | Uncapped touch counter proposed; pivot-bar/retention details G-17/G-10 OPEN |
| L-06 | Geometry vocabulary and full cross-product table supplied; directional cells remain OPEN |
| TS-01 | G-14 required before B4 |
| TS-02 | G-16 required before B3; Bounce must not be invalidated by an ambiguous origin-side test |
| TS-08 | G-16 defines ranking metric before B3/B4 |

Acceptance tests: table-driven test every row, every state/orientation/close combination has exactly one owner-approved result, one touch maximum per H1 bar, and deterministic confirmation-window traces with timestamps. A02 remains a draft until no OPEN transition cells remain.