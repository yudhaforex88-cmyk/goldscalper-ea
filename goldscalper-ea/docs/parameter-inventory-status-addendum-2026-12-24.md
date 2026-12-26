# Parameter Inventory Status Addendum — 2026-12-24

**Status:** Non-normative status supplement; does not revise the locked parameter inventory v0.1 baseline.  
**Baseline file:** `docs/parameter-inventory.md` (preserved unchanged)  
**Normative authority:** `docs/adr-002-alur-logika.md` and `docs/decisions/strategy-decision-register.md`

## Purpose

The v0.1 parameter inventory is an immutable historical snapshot. Its OPEN labels for G-02, G-06 and G-21 reflect the state when that snapshot was authored and must not be edited in place. Current decision status is resolved by the canonical decision register and ADR-002 amendments.

## Current status as of 2026-12-24

- **G-02 — INCORPORATED:** UTC trading-day basis; 00:00:00 UTC inclusive; historical server-time conversion through validated versioned profiles; swap rollover remains separate (A09).
- **G-06 — INCORPORATED:** London/New York weekday union, 0.30 USD/troy oz absolute spread after quote-currency and price-mass-unit normalization, 0.25 ATR_M5 relative spread conditional on valid G-01, and 300% projected margin floor (A10/A11).
- **G-21 — INCORPORATED:** pre-break entry-block/flatten timing, holiday/early-close handling, continuous-symbol Owner-policy gate, and DAILY_FLATTEN treatment of net-loss or UNKNOWN positions (A09/A11).
- **G-01 remains OPEN** and gates activation of the ATR-relative spread rule.

## Control

Do not alter parameter names, types, defaults, optimizer ranges/steps, precision decisions, or CSV schema through this status addendum. Any future parameter-contract change requires its own Owner decision, ADR incorporation, and reviewed implementation change.
