# ADR-002-A02 — Zone state and confirmation-window lifecycle

**Status:** Proposed amendment; not effective until strategy-owner approval and incorporation into ADR-002.  
**Date:** 2026-12-19  
**Findings:** L-03, L-04, L-06

## Evidence boundary

ADR-002 §5.1 defines zone transitions but does not fully define geometry predicates. §5.3 opens a 12-bar M5 confirmation window after an M30 score passes, but does not bind the window to an H1 state/mode identity or specify cancellation when that identity changes. The current `Zone.touches` is an integer without an agreed overflow/capping semantic.

## A02.1 Confirmation-window identity

Proposed identity tuple: `(zone_id, mode_at_open, h1_state_version, opening_m30_bar_time, first_m5_bar_time)`.

- At most one active confirmation window per zone.
- A window is created only by a qualifying M30 close for the currently eligible zone/mode.
- The window counts the next 12 completed M5 bars according to one explicitly selected convention; ADR-002 currently does not clarify whether the M30 bar itself or the next M5 bar is count 1. This boundary must be owner-approved before implementation.
- Cancel the window immediately when the zone becomes INVALID, the zone identity is replaced/removed, or the current mode differs from `mode_at_open`.
- A new M30 close must not silently extend or reopen an active window for the same zone. Re-opening requires the previous window to have ended and a new eligible event.
- Record cancellation reason separately from `WINDOW_EXPIRED`.

## A02.2 Touch counter

Proposed semantic: count every qualifying H1-bar touch once per H1 bar; do not cap the stored count at 2. The count is monotonic for the lifetime of the zone instance. Bounce eligibility is false when touches exceed 2, as stated in ADR-002 §5.1. This avoids losing the distinction between 2 and 3+ touches.

The precise geometric definition of a qualifying touch must use the zone's frozen boundaries and the approved buffer convention. A bar that overlaps the zone counts once, not once per tick. Whether a touch on the pivot-creation bar counts is OPEN until owner decision.

## A02.3 Geometry predicates and state transitions

Define geometry predicates from a frozen zone `[low, high]` and a separately specified buffer `b`:

- `inside`: bar close lies within the zone boundaries.
- `near_outside`: bar close lies outside the zone but within the buffer-expanded boundary.
- `far_outside`: bar close lies beyond the buffer-expanded boundary.
- `crossed_through`: the approved H1 close condition has moved from one side to the other under the zone's directional definition.

This amendment does not assign a numeric buffer or infer a zone thickness formula. Those remain tied to strategy-owner decisions.

Proposed deterministic transition skeleton:
| Current state | H1 close classification | Next state | Required action |
|---|---|---|---|
| UTUH | inside / near_outside | UTUH | increment touch at most once for this H1 bar if touch predicate is met |
| UTUH | far_outside in breakout direction | TERTEMBUS | freeze transition evidence; recalculate mode at T2 |
| UTUH | far_outside opposite/invalidating direction or crossed_through | INVALID | cancel zone pending/window; begin approved lock |
| TERTEMBUS | continuation consistent with breakout | TERTEMBUS | preserve trend state |
| TERTEMBUS | returns into zone or crosses to invalidating side | INVALID | cancel pending/window; begin approved lock |
| INVALID | any | INVALID | no reactivation; remove only under approved lock/removal policy |

The exact mapping of “breakout direction”, “opposite side”, and “crossed_through” depends on support/resistance orientation and zone geometry. The owner must approve those directional predicates; implementation must not infer them from a generic low/high test.

## L-03/L-04/L-06 disposition

- L-03: confirmation window must bind to zone/mode/H1 state; cancellation and no-extension rules proposed.
- L-04: uncapped lifetime touch count proposed; Bounce eligibility threshold remains the ADR-002 stated >2 rule.
- L-06: predicate vocabulary and transition skeleton supplied; directional geometry and buffer formula remain OPEN.

## Acceptance tests

1. H1 mode/state change cancels an existing window; the next M30 close cannot extend that same window implicitly.
2. Two zones have independent windows and cannot overwrite each other's identity.
3. Three or more touches remain represented as 3+; Bounce eligibility is false after the third qualifying touch.
4. Multiple ticks in one H1 bar increment touches at most once.
5. Every zone state and directional geometry case has a deterministic expected transition before implementation.
