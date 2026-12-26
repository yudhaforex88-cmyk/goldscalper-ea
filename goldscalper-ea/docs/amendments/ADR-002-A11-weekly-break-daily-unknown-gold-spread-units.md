# ADR-002-A11 — Weekly Break, DAILY_LOCK UNKNOWN and Gold Spread Unit Decisions

**Decision date:** 2026-12-24  
**Owner:** Project Owner / Strategy Owner  
**Status:** APPROVED AND INCORPORATED — independent re-audit pending  
**Findings addressed:** F-01, F-02, F-03, F-06, F-08  
**Normative authority:** ADR-002 remains the sole normative source.

## 1. Owner approval

The Project Owner explicitly approved the five remediation recommendations for F-01, F-02, F-03, F-06 and F-08 on 2026-12-24. This amendment record captures the approved policy for incorporation into ADR-002 and affected design documents. Its presence alone does not close the audit findings or make PR #8 acceptable.

## 2. G-21 — weekly-break pre-entry block and flatten

1. Friday 19:00 UTC remains the latest fixed Friday entry-block boundary.
2. Resolve the final eligible trading-session close immediately preceding a validated weekly market interruption. This includes the normal weekend closure and a dated holiday/early-close extension.
3. The pre-break entry-block trigger is the earlier of Friday 19:00:00 UTC or 60 minutes before the validated close of that final eligible session.
4. From that earlier trigger, block all new exposure-increasing actions: new OP1 entries and every pending OP2/OP3 fill. Cancel GoldScalper virtual pending OP2/OP3 at the same trigger, before evaluating a same-tick fill.
5. Flatten only GoldScalper-owned positions on the active managed symbol, identified by Magic Number/ownership key and symbol, 60 minutes before the validated final-session close. Manual positions and positions belonging to another EA remain excluded.
6. If Friday is CLOSED and Thursday is the final session before the extended break, derive the trigger from Thursday's validated close. Do not wait until Friday 19:00 UTC.
7. Keep the pre-break block active throughout the scheduled interruption. Release it only at the opening of the next validated weekly trading session; the ordinary strategy session gate must still pass.
8. A symbol/profile with no weekly interruption (continuous/24-7 schedule) has no inferred weekly flatten time. Mark the weekly-break policy UNKNOWN / OWNER POLICY REQUIRED; block exposure/fills that depend on this policy and preserve safe protective management. A separate Owner decision is required before enabling that symbol under the weekly-break policy.
9. Missing, stale, partial, conflicting or ambiguous schedule/exception data is UNKNOWN: block new entries and pending fills, preserve protective management, emit a critical diagnostic, and do not invent a close time or emergency flatten.

## 3. G-06 — eligible session weekdays

The approved London and New York intervals remain unchanged. Each window is eligible only Monday through Friday in its own named timezone's local calendar. Saturday and Sunday are ineligible, even if a broker symbol reports a Sunday opening session. London and New York DST rules remain independent and date-aware; eligibility is their union.

## 4. G-21 — DAILY_LOCK UNKNOWN disposition and cost attribution

1. During DAILY_FLATTEN, close an OP when its reconstructed per-position net P/L is strictly below zero OR UNKNOWN. An OP with net P/L equal to or above zero is not closed by the losing-OP rule.
2. Reconstruct position results using current floating profit and current swap, plus attributable commission and fee amounts from deal history linked by stable position identifier (POSITION_IDENTIFIER / DEAL_POSITION_ID).
3. Include attributable entry and partial-exit commissions/fees already recorded for the position. Preserve broker-reported signs. Do not include hypothetical future close costs that have not been charged.
4. If history is incomplete, a fee/commission cannot be linked unambiguously, or accounting inputs are unavailable/inconsistent, classify the result as UNKNOWN and close the position during DAILY_FLATTEN; do not silently omit costs.
5. Deposits, withdrawals, credits, balance adjustments and equity-baseline treatment remain governed by G-09.

## 5. G-06 — normalize all gold spread values to USD per troy ounce

1. The absolute spread policy unit is USD per troy ounce for every supported gold symbol, not merely symbols quoted in USD or priced per troy ounce.
2. A validated symbol profile must identify quote currency and the mass unit represented by one quoted price unit (for example, troy ounce, gram or kilogram). Do not infer the mass unit from display name, symbol name or contract size.
3. Normalize using: spread_USD_per_troy_ounce = spread_quote_per_mass_unit × mass_units_per_troy_ounce × USD_per_quote_currency.
4. For USD-per-gram, use 31.1034768 grams per troy ounce. A spread of USD 0.30 per gram is approximately USD 9.331 per troy ounce and exceeds the USD 0.30/oz cap.
5. Native spread points are `(Ask - Bid) / SYMBOL_POINT` in the active symbol's native quote-price units. The absolute acceptance comparison remains in the normalized domain: `spread_USD_per_troy_ounce <= USD 0.30`. Never divide a normalized USD/oz value directly by native `SYMBOL_POINT`. If a points equivalent of the normalized cap is needed for telemetry, convert USD/oz back to the active symbol's native quote-price unit using the inverse validated quote-currency and mass-unit conversions, then divide by `SYMBOL_POINT`. Continue validating positive `SYMBOL_POINT` and `SYMBOL_TRADE_TICK_SIZE`. The absolute USD 0.30/oz and relative 0.25 ATR_M5 comparisons remain inclusive; the relative test remains conditional on valid G-01.
6. Unknown, stale, invalid or conflicting quote-currency, mass-unit, conversion, point or tick metadata makes normalized spread UNKNOWN and blocks new exposure. Never compare a raw per-gram/per-kilogram spread directly with the per-troy-ounce limit.

## 6. Acceptance tests required

- Friday close at 18:45 UTC: block begins at 17:45 UTC; no OP1 entry or pending fill after that time.
- Friday close at 20:00 UTC: block begins at 19:00 UTC.
- Friday close at 21:58 UTC: block begins at 19:00 UTC; flatten still occurs 60 minutes before close.
- Friday CLOSED with Thursday early close: use the validated Thursday final-session close.
- Friday CLOSED without a valid preceding close, stale/ambiguous override, and continuous/24-7 symbol: UNKNOWN/OWNER POLICY REQUIRED; block dependent exposure/fills and preserve protection.
- Weekend dates: London/New York session eligibility OFF; pre-break block is released only at the next validated weekly session open, and the ordinary session gate still applies.
- DAILY_LOCK: net P/L < 0 closes; = 0 and > 0 do not; UNKNOWN closes.
- Cost attribution: entry commission, partial-exit fees, position swap, incomplete deal history and an unassignable fee.
- Spread units: USD/oz, USD/gram, non-USD quote conversion and unknown mass-unit/currency conversion.

## 7. Scope and status

This amendment supplements the relevant A09 Friday/DAILY_LOCK clauses and A10 spread-policy clause. It does not change G-09, MQL5 source, parameter values/ranges/steps, the locked parameter-inventory v0.1 baseline or CSV schema. The normative wording and dated history entry are incorporated in ADR-002 §5.5 and §12–§13. This amendment remains subject to exact-HEAD technical re-review; its incorporated status does not itself close the audit findings.

**Owner approval record:** explicit Project Owner response “setuju”, recorded 2026-12-24.
