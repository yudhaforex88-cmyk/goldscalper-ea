# Strategy Decision Register — GoldScalper EA

**Status:** Non-normative. All rows marked OPEN remain undecided.  
**Authority:** Strategy owner for strategy behavior; engineering owner for implementation conventions. An auditor's proposal is not an owner decision. Architecture decisions outside G-01 through G-30 are recorded separately and do not close or override any G item.

## Status vocabulary
- **OPEN:** no decision; implementation default is prohibited.
- **PROPOSED:** a candidate or interpretation exists, but is not approved.
- **APPROVED:** the named owner explicitly approved the exact decision text and date.
- **INCORPORATED:** approved text is present in a cited ADR-002 section and amendment history.

APPROVED is not equivalent to INCORPORATED. Missing approval date or ADR reference means the item is not incorporated.

## Decision records

| ID | Exact decision required | Affected batch | Evidence / source | Owner | Status | Approval date | ADR-002 incorporation | Alternatives / notes |
|---|---|---|---|---|---|---|---|---|
| G-01 | ATR timeframe and period for each H1/M5 use | B2–B5 | ADR-002 §§5–6; D-series | Strategy owner | OPEN | — | — | No ATR default may be inferred |
| G-02 | Day rollover timezone and exact boundary | B1, B5 | ADR-002 §4.1; Clock; A09 | Strategy owner | INCORPORATED | 2026-12-24 | ADR-002 §4.1, §12; A09 | UTC calendar basis; 00:00:00 UTC inclusive; broker time conversion uses validated historical versioned profile; swap rollover is separate; unknown profile is UNKNOWN/fail-closed for dependent new exposure. |
| G-03 | Zone thickness/geometry formula and pivot-edge convention | B3 | ADR-002 §5.1; L-06; TS-02 | Strategy owner | OPEN | — | — | Numeric thickness and directional semantics remain unset |
| G-04 | TP1/TP2/TP3, BE trigger, R denominator, basket aggregation and TP priority | B4, B6, B7 | ADR-002 §§5.4, 8; L-01/L-09 | Strategy owner | OPEN | — | — | Required by TradePlan and outcome metrics |
| G-05 | M30 score components, weights, normalization and profile-specific calculation | B4 | ADR-002 §§5.3, 8 | Strategy owner | OPEN | — | — | No inferred weights |
| G-06 | Session schedule, broker timezone/DST, absolute/relative spread thresholds, projected margin level threshold/units and invalid-data behavior | B1, B5, B6 | ADR-002 §5.5; A09/A10/A11; F-03/F-08 | Strategy owner | INCORPORATED | 2026-12-24 | ADR-002 §5.5, §12–§13; A10/A11 | London/New York union, Monday–Friday in each local timezone; absolute spread 0.30 USD/troy oz after quote-currency + mass-unit normalization; relative <= 0.25 ATR_M5 only with valid G-01; projected margin_level >= 300%, equality accepted; OrderCheck true + retcode 0; invalid inputs => UNKNOWN/block. Locked policy, not optimizer input. |
| G-07 | request_hash canonical fields and OP1 deviation/slippage policy | B0, B6 | ADR-002 §3.1 request_hash and OrderExecutor.Open | Strategy owner + engineering owner | OPEN | — | — | D-02/D-03 are hash precision/constants findings, not the source for request policy |
| G-08 | Meaning, unit, source and lifecycle of tolerance_used; alternatively remove it before schema freeze | B7 | ADR-002 §7.3 | Strategy owner | OPEN | — | — | Do not create a default column meaning |
| G-09 | Treatment of deposits, withdrawals, credits and balance adjustments for both lifetime equity peak and day-start equity/DAILY_LOCK comparison, including comparison boundary | B5 | ADR-002 §6; RS-03 | Strategy owner | OPEN | — | — | Cover both peak-DD and daily lock; non-trading cash flows must not be treated as trading P/L implicitly |
| G-10 | Zone touch/counter retention when a zone exits/re-enters top-four ranking or is removed | B3 | ADR-002 §5.1; L-04 | Strategy owner | OPEN | — | — | Preserve identity/counter policy explicitly |
| G-11 | Exact 12-H1-bar lock semantics for INVALID zones, including start bar and expiry boundary | B3 | ADR-002 §5.1; L-03/L-06 | Strategy owner | OPEN | — | — | Start/end inclusion must be explicit |
| G-12 | Evaluation unit for “trade”: OP, basket, or both; corresponding sample-count convention | B7, B8 | ADR-002 §8.2; O-04 | Strategy owner | OPEN | — | — | OPs sharing a basket SL are not automatically independent observations |
| G-13 | DD-tier thresholds, boundary comparison (>= or >), hysteresis behavior, and status of the existing “1%” hysteresis text | B5 | ADR-002 §6.1; A04; RS-01 | Strategy owner | OPEN | — | — | Existing text is not treated as approved threshold policy |
| G-14 | Which M5 bar is count 1 in the 12-bar confirmation window and the exact event that opens it | B4 | A02.1; TS-01; explicit Owner approval of Option B (2026-12-21) | Strategy owner | APPROVED | 2026-12-21 | ADR-002 §5.3, §12 | Exclude the M5 candle whose close timestamp equals the M30 window-opening timestamp; bar 1 is the first completed M5 candle with close timestamp strictly later; bar 12 is inclusive and evaluated before WINDOW_EXPIRED is emitted |
| G-15 | T5 retry policy; whether TradePlan/RR is frozen or recalculated on each attempt; behavior across session/weekend bar gaps | B4, B6 | A01.3; TS-05 | Strategy owner | OPEN | — | — | No implicit retry or expiry behavior |
| G-16 | Zone orientation (support/resistance), breakout direction, invalidating side, crossed_through semantics, and distance metric/reference price for top-four ranking and nearest-zone conflict | B3, B4 | A02.3; TS-02; TS-08 | Strategy owner | OPEN | — | — | Must resolve every state/orientation/close-class cell |
| G-17 | Whether a touch on the pivot-creation H1 bar counts, and the exact touch predicate | B3 | A02.2; TS-02 | Strategy owner | OPEN | — | — | Per-bar de-duplication alone does not decide pivot-bar inclusion |
| G-18 | Numerical definitions for M5 pin bar, engulfing and minor-structure break patterns | B4 | ADR-002 §5.3 step 3 | Strategy owner | OPEN | — | — | Candle/body/wick/structure comparisons need deterministic definitions |
| G-19 | Pending OP2/OP3 behavior on basket SL, full TP, BE and flatten; terminal BasketState/CLOSED rule and cooldown start event | B6 | A03; TS-03/TS-06 | Strategy owner | OPEN | — | — | No pending OP may survive a terminal basket event by inference |
| G-20 | Meaning of SPREAD_WIDE/MARGIN_LOW defer; retry and broker-rejection policy; partial-fill/partial-close handling | B6 | A03; TS-04/TS-06 | Strategy owner | OPEN | — | — | Distinguish per-tick defer from terminal SKIPPED/REJECTED |
| G-21 | Weekly/Friday market-break timing, close-time source, pending-cancel event, position scope and DAILY_LOCK whole-OP losing/UNKNOWN P/L basis | B1, B5, B6 | ADR-002 §5.5; A09/A11/A12; F-02 | Strategy owner | INCORPORATED | 2026-12-24; refined 2026-12-25 via A12 | ADR-002 §5.5, §12–§13; A09/A11/A12 | Weekly-break timing, pending cancellation, close-time source and flatten scope remain as approved in A09/A11. DAILY_FLATTEN now evaluates whole-OP lifecycle P/L including realized partial exits, remaining floating P/L, realized/current swap and attributable commissions/fees exactly once; incomplete/ambiguous accounting => UNKNOWN. F-01 ownership guard takes precedence. |
| G-22 | Approve identity hierarchy and parameter canonicalization: param_hash covers only the canonical 11-field optimized vector; constants_hash covers behavior-affecting constants; logic_hash identifies the versioned strategy logic/contracts manifest; run_fingerprint identifies exact configuration/build; compatibility_key defines pooling dimensions; run_key identifies one execution; provisional constants identity is provenance-only. Scales: integer inputs ×1; MinSwingH1Atr ×10; MinSwingM5Atr ×100; BreakBufferAtr ×100; MinRR ×10; SLBufferAtr ×100; NewsSLFactor ×10. V2 canonical payload; binary64 acceptance maximum 1 ULP. | B0, B7 | ADR-002 §8.4; ADR-002-A05; ADR-002-A07; ADR-CODING-B0 §2; BC-01/02/03 | Engineering owner + strategy owner | APPROVED | 2026-12-21 | ADR-002 §8.4; A07 | Scale/tolerance subdecision approved 2026-12-21. Preserve no-rounding, off-grid .set, and provenance exclusion. Inventory v0.1 remains unchanged. |
| G-23 | Counterfactual outcome convention: horizon, price side, hypothetical entry/exit, R denominator, computation owner, censoring and treatment of signals structurally unable to execute | B4, B7 | Evaluation protocol §3; CV-01 | Strategy owner | OPEN | — | — | T2 threshold selection is blocked until approved |
| G-24 | Whether a separate research-risk mode exists; if so, exact behavior, identity/hash and relationship to production DD tiers | B5, B7, B8 | CV-06 | Strategy owner | OPEN | — | — | No such mode is assumed by the current ADR |
| G-25 | Statistical acceptance policy: neighbor stability, inferential method/multiple-testing correction, stressed-cost magnitudes and regime concentration limits | B8 | O-07/O-08/O-10/O-11; CV-01 | Strategy owner | OPEN | — | — | Every numeric threshold must be frozen before data inspection |
| G-26 | Embargo duration, state reset/warm-up policy, absolute holdout dates, and development/acceptance periods excluding holdout | B3–B8 | Dataset manifest §7; CV-02/CV-03 | Strategy owner + research owner | OPEN | — | — | Split design must be frozen from data-availability inventory before EA runs |
| G-27 | Whether MT5 optimizer passes may be used for selection and how every generated/failed/unexported pass is counted | B8 | Trial ledger; CV-07 | Strategy owner + research owner | OPEN | — | — | No optimizer result is fully accounted until pass enumeration is verifiable |
| G-28 | Exact log_floor threshold value and whether inclusion is score > floor or score >= floor | B4, B7 | ADR-002 §7.2; open-items item 10 | Strategy owner | OPEN | — | — | Do not infer boundary from current example value |
| G-29 | Confirm that MinRR is a signal-eligibility test applied by SignalBuilder using RR produced by TradePlanner, or choose another explicit owner/stage | B4 | ADR-002 §5.3 step 4; A01.1; AR-01 | Strategy owner | OPEN | — | — | Current ADR places RR rejection at signal stage; amendment must preserve or explicitly change it |
| G-30 | Confirm the shared pure calculation contract for initial TradePlan levels and live ExitManager recalculation, including who owns live TP/SL/BE state | B4, B6 | ADR-002 §2/§5.4; A01.1; AR-02 | Strategy owner for formulas; engineering owner for module boundaries | OPEN | — | — | Avoid duplicate formula implementations |

### G-14 — Owner decision record (2026-12-21)

**APPROVED — Option B.** The 12-bar M5 confirmation window is opened by the qualifying M30 close event. The M5 candle that closes at the same timestamp as that opening event is excluded. Bar 1 is the first completed M5 candle whose close timestamp is strictly later than the opening timestamp. Bars are counted from 1 through 12 inclusive. Bar 12 must be evaluated for the required mode-specific pattern before expiry is determined. If no qualifying pattern has appeared after bar 12 is evaluated, the window result is `WINDOW_EXPIRED`. A qualifying pattern on bar 12 remains eligible for the existing downstream checks.

**Boundary:** this approval decides only the count boundary and expiry evaluation order for G-14. It does not approve the other A02 proposals, zone geometry/transitions, pattern definitions, retry behavior, session-gap handling, or any other OPEN decision.

**Acceptance trace:** for an M30 pass at 10:30:00, the M5 candle `[10:25, 10:30)` is excluded; `[10:30, 10:35)` is bar 1; `[11:25, 11:30)` is bar 12. A qualifying pattern on bar 12 is processed; absent a qualifying pattern across bars 1–12, `WINDOW_EXPIRED` is emitted only after bar 12 is evaluated.


### G-02 — Owner decision record (2026-12-24)

**APPROVED AND INCORPORATED.** Trading-day calendar basis is UTC. The EA trading day changes at 00:00:00 UTC, inclusive for the new UTC calendar date. Broker server timestamps are normalized only through explicit, versioned, date-valid broker time/DST profiles. Unknown, stale, conflicting or ambiguous time metadata yields `UNKNOWN`; no other broker's settings may be substituted. Swap rollover does not reset EA daily counters, release `DAILY_LOCK`, or alter the trading-day key. Strategy Tester must deterministically reproduce conversion from the historical server-time stream and matching profile version; `TimeGMT()` is not a historical offset source. G-09 retains cash-flow/equity-baseline ownership.

### G-06 — Owner completion record (2026-12-24)

**APPROVED AND INCORPORATED via A10/A11 (2026-12-24).** Session eligibility is the union of London 08:00 inclusive–17:00 exclusive (`Europe/London`) and New York 08:00 inclusive–17:00 exclusive (`America/New_York`), Monday–Friday in each session's own local calendar, with independent versioned DST rules; the combined session remains ACTIVE while either session is active and session-end pending cancellation occurs only on ACTIVE -> OFF. Absolute spread cap is 0.30 USD per troy ounce for every supported gold symbol after quote-currency and price-mass-unit normalization. Native spread points are `(Ask-Bid)/SYMBOL_POINT`; a normalized USD/oz cap must be converted back to native quote-price units before any points-equivalent calculation. Both absolute cap and relative `(Ask-Bid)/ATR_M5 <= 0.25` must pass; equality is accepted. The relative cap is conditional on approved/valid G-01 ATR. The controlling projected margin metric is `MqlTradeCheckResult.margin_level` in percent, with minimum 300% and equality accepted (`>=`). Invalid/missing ATR, invalid quote-currency/mass-unit conversion, invalid point/tick metadata, or unavailable/invalid `OrderCheck()` projected result => UNKNOWN and block new exposure; safe protective management continues. These policy thresholds are not optimizer inputs.

### G-21 — Owner decision record (2026-12-24; A09 amended by A11)

**APPROVED AND INCORPORATED.** The pre-break entry-block trigger is the earlier of Friday 19:00 UTC or 60 minutes before the validated final trading-session close before a weekly interruption. It blocks OP1 entries and all pending fills; virtual pending OP2/OP3 are cancelled before same-tick fill. The policy applies to Friday closes and validated dated holiday/early-close interruptions, including Friday CLOSED with an earlier final session. Flatten only GoldScalper-owned positions on the active managed symbol 60 minutes before validated final close. Unknown or invalid schedule data blocks new entries/fills, preserves protection and never invents a close time. Continuous/24-7 symbols require a separate Owner weekly-break policy and remain UNKNOWN for dependent exposure until that policy exists. Keep the weekly block active through the interruption and release only at the next validated weekly session opening; the independent session gate still applies.

Under A12, DAILY_FLATTEN evaluates whole-OP lifecycle P/L: realized trade P/L from all partial/exit deals + remaining floating P/L + realized swap + current remaining-position swap + attributable entry/exit commissions and fees, each component exactly once. Require stable POSITION_IDENTIFIER / DEAL_POSITION_ID and an explicit unique OP-to-position mapping; preserve broker-reported signs and exclude hypothetical future close costs. Incomplete history, ambiguous mapping or unassignable costs => UNKNOWN. For verified ownership, negative closes, zero/positive do not close, and UNKNOWN closes. F-01 MIXED/UNKNOWN netting ownership takes precedence and prohibits aggregate close/modify. G-09 continues to govern deposit, withdrawal, credit, balance-adjustment and equity-baseline semantics.

**Boundary:** G-02, G-06 and G-21 remain APPROVED AND INCORPORATED. A11 amends the specified G-06/G-21 behavior; it does not authorize B1 source implementation. G-01 remains independently OPEN and gates activation of ATR-relative spread.
### A11 — Owner supplemental decision record (2026-12-24)

**APPROVED AND INCORPORATED.** The Project Owner's 2026-12-24 decisions remain preserved as historical evidence in ADR-002-A11 and ADR-002 §5.5. A11's original record is not overwritten by A12.

### A12 — Owner supplemental decision record (2026-12-25)

**APPROVED AND INCORPORATED.** The Project Owner approved F-01 (exclusive symbol ownership for netting accounts) and F-02 (whole-OP lifecycle P/L reconstruction) on 2026-12-25. Normative wording is in ADR-002 §5.5 and `docs/amendments/ADR-002-A12-netting-ownership-whole-op-lifecycle-pl.md`. A12 is the controlling current decision for F-01 netting ownership and refines/supersedes the earlier DAILY_FLATTEN accounting wording for F-02 in the current PR #8 Owner Decision Pack. A11 remains unchanged historical evidence; its other findings and decisions are unaffected. This approval does not authorize source implementation, merge, or release.

## Architecture decisions (separate from G-01 through G-30)

| ID | Approved architecture decision | Owner | Status | Approval date | ADR-002 incorporation |
|---|---|---|---|---|---|
| ARCH-01 | GoldScalper EA is intended for supported MT5 brokers; Exness is a sample development/testing profile only. Broker-specific identity, time/DST, symbol mapping/specifications, sessions and dated exceptions must be discovered or supplied through validated versioned profiles. Broker data must not become strategy branches or universal defaults. Unknown/stale/conflicting required metadata blocks dependent new exposure without silently substituting Exness settings; safe protective management of existing EA-owned positions continues. B1 must pass cross-broker acceptance, not Exness-only smoke testing. | Project Owner | INCORPORATED | 2026-12-24 | ADR-002 §3.4, §9 (B1), §10; A08 |
| ARCH-02 | Netting-mode accounts may be managed only when each managed symbol is exclusively controlled by GoldScalper. Stable position identifiers and deal history establish continuity; Magic Number alone is insufficient. MIXED/UNKNOWN ownership blocks new exposure/fills, prohibits aggregate position modification/closure, preserves broker-side protection and requires flat-symbol recovery. Hedging behavior remains unchanged. | Project Owner | INCORPORATED | 2026-12-25 | ADR-002 §5.5, §12–§13; A12 |

**Boundary:** ARCH-01 and ARCH-02 are architecture decisions. They do not approve or close G-01 through G-30; each G decision retains its independently recorded status.

The ARCH-01 row is a concise index. Its complete approved decision text and cross-broker acceptance gate are maintained in `docs/amendments/ADR-002-A08-cross-broker-portability.md`; ADR-002 §3.4 is normative. `INCORPORATED` means the exact approved decision has been placed in ADR-002 and recorded in its amendment history.

## Governance rules
1. No code, fixture, parameter file, or subordinate document may choose an implicit default for an OPEN item.
2. Each record must include exact decision text, owner, approval date, rationale, evidence, affected ADR sections and test/migration requirements.
3. APPROVED does not mean INCORPORATED. Only set INCORPORATED after ADR-002 contains the normative decision and a dated history entry.
4. Rejected proposals remain traceable with status and rationale.
5. An audit recommendation is not an owner decision.
6. If sources conflict, pause the affected implementation and reconcile ADR-002 before changing code.