# ADR-002-A10 — G-06 Spread and Projected Margin Defaults

**Decision date:** 2026-12-24  
**Owner:** Project Owner / Strategy Owner  
**Status:** APPROVED AND INCORPORATED  
**Completes:** the remaining G-06 policy inputs first partially recorded in ADR-002-A09  
**Normative source:** `docs/adr-002-alur-logika.md` §5.5  
**Tracking source:** `docs/decisions/strategy-decision-register.md`

## 1. Owner approval

The Project Owner explicitly approved the proposed initial baseline values and their associated comparison/failure behavior in response to the recommendation: “baik setuju”. The values below are fixed strategy/risk-policy defaults for baseline testing; they are not optimizer inputs.

## 2. Absolute and relative spread

1. Absolute hard cap for USD-quoted XAUUSD is **0.30 USD per troy ounce**.
2. Derive points dynamically: `spread_points = (Ask-Bid)/SYMBOL_POINT`; `spread_cap_points = 0.30/SYMBOL_POINT`. For point 0.01 this equals 30 points; for point 0.001 this equals 300 points. Do not hardcode either point count as a universal value.
3. The absolute comparison is inclusive: pass when normalized `spread_price <= 0.30` USD/oz.
4. The already approved relative spread cap is `spread_price/ATR_M5 <= 0.25`, also inclusive. Both absolute and relative tests must pass.
5. `SYMBOL_POINT` and `SYMBOL_TRADE_TICK_SIZE` must be valid and positive. For non-USD-quoted gold symbols, normalize quote-price spread to USD/oz using a valid, versioned currency conversion profile. If conversion or symbol metadata is invalid/unavailable, spread status is UNKNOWN and new exposure is blocked.
6. If G-01 ATR definition or runtime ATR M5 is invalid/unavailable, the relative test is UNKNOWN and new exposure is blocked. No absolute-only fallback is permitted. G-01 remains an independent OPEN decision and must be approved before the ATR-relative test is activated.

## 3. Projected margin

1. The controlling metric is `MqlTradeCheckResult.margin_level`, i.e. the projected margin level after the candidate trade operation.
2. Minimum projected margin level is **300%**.
3. Equality is accepted: exposure may proceed only when a validated projected margin level is `>= 300.0`.
4. Run `OrderCheck()` for the exact candidate request before every exposure-increasing operation, including OP1 and each OP2/OP3 fill attempt.
5. If `OrderCheck()` returns false, its retcode/result fields are invalid or inconsistent, or `margin_level` is unavailable/non-finite, classify the result as UNKNOWN and block new exposure. A true return value alone does not guarantee execution; B6 still handles the actual server response.
6. Safe protective management of existing EA-owned positions must remain available while new exposure is blocked. G-20 retains retry/defer/skip and partial-fill behavior.

## 4. Session and optimizer boundary

The session schedule previously approved in A09 remains: London 08:00–17:00 Europe/London and New York 08:00–17:00 America/New_York, union with independent versioned DST rules. The combined session remains ACTIVE while either session is active.

The absolute spread cap 0.30 USD/oz, relative cap 0.25 ATR_M5, projected margin floor 300%, session intervals, and their equality boundaries are locked policy, not optimizer parameters.

## 5. Incorporation

- ADR-002 §5.5 records these normative policy rules.
- The canonical decision register records G-06 as INCORPORATED on 2026-12-24.
- `docs/open-items.md`, B1 Account & Clock specification, implementation roadmap, and Project Continuity Checkpoint are synchronized.
- No MQL5 source, parameter inventory baseline, optimizer ranges/steps, or CSV schema is changed by this decision.
- G-01 remains OPEN independently; it controls the ATR M5 calculation used by the relative spread rule.

**Owner approval record:** explicit Project Owner response “baik setuju” to the recommended baseline values, inclusive comparison boundaries, and fail-closed behavior, recorded 2026-12-24.