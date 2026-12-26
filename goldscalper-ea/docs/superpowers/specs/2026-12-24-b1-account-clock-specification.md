# B1 Account & Clock Engine — Technical Specification Proposal

**Document ID:** GS-B1-SPEC-2026-12-24  
**Status:** DOCUMENTATION REMEDIATION — F-01/F-02 OWNER DECISIONS APPROVED 2026-12-25; AUDIT CHAT EXACT-HEAD REVIEW PENDING  
**Baseline repository:** `yudhaforex88-cmyk/goldscalper-ea`  
**Baseline branch:** `docs/g22-document-control`  
**Baseline HEAD:** `3d7bf1c193992c21afb48b4eb1d128478646c29a2dfaacd7894ce3d0964f90ac`  
**Working branch:** `docs/b1-account-clock-design`  
**Normative authority:** `docs/adr-002-alur-logika.md` and the Owner decision register  
**Purpose:** define the B1 engineering design and make G-02, G-06 and G-21 decision requirements explicit before implementation.

> G-02, G-06 and G-21 are Owner-approved and incorporated through ADR-002-A09/A10/A11 (2026-12-24). The later Owner-approved ADR-002-A12 (2026-12-25) is authoritative for the current PR #8 F-01 netting-ownership and F-02 whole-OP lifecycle accounting requirements; A11 remains unchanged historical evidence. G-01 remains independently OPEN and gates activation of the relative ATR spread test. These approvals do not change CSV schema or authorize source implementation. Audit Chat must review the resulting exact HEAD before Owner acceptance/merge.

> **Approved architecture and strategy overlay — ARCH-01/A08, G-02/A09, G-06/A10–A11 and G-21/A09–A11 (2026-12-24):** Exness remains a sample profile only. G-02/G-06/G-21 are incorporated; A11 amends pre-break timing, holiday/early-close and continuous-symbol handling, weekday session eligibility, DAILY_LOCK UNKNOWN closure, and gold spread normalization to USD/oz. G-01 remains OPEN independently.

## 1. Executive decision boundary

B1 is the account identity, account/symbol capability discovery, and deterministic time foundation. Its job is to publish validated runtime facts and time/session snapshots to later modules. It must not own entry authorization, risk decisions, order execution, or position management.

The current B0 source contains:
- `Core/Clock.mqh`: `GS_NowGMT()` and `GS_IsNewBar()`; this is a partial interface, not a complete broker-aware clock.
- `Account/AccountProfile.mqh`: an empty skeleton.
- `Core/Types.mqh`: a basic `AccountProfile` structure, without a runtime discovery contract.
- `GoldScalper.mq5`: no B1 event integration; `OnTick()` currently contains no trading logic.

B1 deliverables proposed:
1. A runtime `BrokerIdentity` reader.
2. A `BrokerProfileResolver` that maps known identity patterns to explicit time-policy metadata; it must not infer timezone from a server name.
3. A completed `AccountProfile` discovery layer.
4. A separate symbol-trading specification snapshot so account facts and symbol facts are not conflated.
5. A broker-aware `Clock` contract for server timestamps, UTC normalization, trading-day identity, and session/market-session snapshots.
6. Deterministic tests for timezone transitions, rollover boundaries, session schedules, unknown profiles, and restart behavior.

The actual enforcement of `SESSION_OFF`, `SPREAD_WIDE`, and `MARGIN_LOW` remains in B5 filters/risk. B1 supplies their inputs and time/session facts. Friday entry blocking and flatten execution remain in the later guard/trade layers; B1 supplies the time and broker-session schedule needed by those layers.

## 2. Scope and exclusions

### In scope — B1

- Read account company, server, currency, trade mode, leverage and margin mode from MT5 runtime APIs.
- Read symbol properties required for later risk and execution, including point, digits, tick size/value, contract size, volume min/max/step and trade-session schedule.
- Keep account identity, broker time policy and symbol trading specification as distinct data contracts.
- Establish one authoritative server-time snapshot per event.
- Convert server timestamps to UTC only when an explicit, date-aware broker time policy is available.
- Define trading-day identity and rollover boundary as an Owner decision.
- Resolve London/New York session windows through explicit timezone rules once approved.
- Read regular symbol trading sessions and support dated exception/override data for holidays and early closes.
- Define how unknown or incomplete broker/time profiles are surfaced to downstream filters.
- Persist or reconstruct only the minimum state needed to avoid duplicate rollover events after EA restart, subject to the approved persistence design.

### Explicitly out of scope

- Implementing `SessionFilter`, `SpreadFilter`, `NewsFilter`, `EquityGuard`, `LotCalculator` or `RiskGate` (B5).
- Sending, modifying or closing orders (B6).
- Selecting strategy sessions, spread limits, margin thresholds or Friday policy without Owner approval.
- Changing risk percentages, DD tiers, cash-flow treatment or strategy inputs.
- Adding broker identity columns to G0 CSV schema 1.1. Any telemetry/schema addition requires a separate change-impact and Owner decision.
- Storing account login, password, investor password, account number, personal identifiers or credentials in source, logs, committed fixtures or documentation.

## 3. Runtime identity and capability discovery

### 3.1 MT5 runtime identity

The implementation should read, not hardcode, the connected terminal/account identity:

| Runtime fact | MQL5 source | Required handling |
|---|---|---|
| Broker/company name | `AccountInfoString(ACCOUNT_COMPANY)` | Trim and retain exact raw value; normalized comparison value may be derived separately |
| Trade server | `AccountInfoString(ACCOUNT_SERVER)` | Retain exact raw value; do not parse timezone from its text |
| Account currency | `AccountInfoString(ACCOUNT_CURRENCY)` | Runtime fact |
| Trade mode | `AccountInfoInteger(ACCOUNT_TRADE_MODE)` | Preserve enum value and decoded label |
| Margin mode | `AccountInfoInteger(ACCOUNT_MARGIN_MODE)` | Preserve enum value and decoded label |
| Leverage | `AccountInfoInteger(ACCOUNT_LEVERAGE)` | Runtime fact; not a substitute for margin checks |

Raw identity fields are runtime observations, not source-code constants. A development smoke test may compare the detected values with an expected local test profile. That expected identity does not need to be committed to the repository.

### 3.2 Broker profile resolution

Broker identity and broker time policy are different things. MT5 account information exposes company/server labels, but the resolver must not assume that a label itself proves the server's UTC offset or historical DST rules.

A broker profile, when available, must explicitly contain:
- Stable profile key and version.
- Identity match rules (company and server pattern/exact match).
- Server timezone policy, including historical offset/DST transitions or a fixed-offset declaration with validity dates.
- Source and review date for the timezone policy.
- Whether regular symbol-session metadata is available and trusted.
- Any dated holiday/early-close override source and its version.
- A clear validity interval.

Resolver outputs:
- `PROFILE_MATCHED`: exact supported profile and time policy found.
- `PROFILE_PARTIAL`: identity matched but one or more required time/schedule facts are missing.
- `PROFILE_UNKNOWN`: no profile match.
- `PROFILE_CONFLICT`: more than one profile matches or metadata contradicts itself.

Unknown/partial profiles may still expose raw account/symbol facts. Downstream modules requiring UTC/session certainty must treat time eligibility as UNKNOWN and fail closed for new entries. Existing-position protection and close operations must not be blocked by profile failure.

No broker name, trade-server name, timezone offset, server DST rule or credentials are hardcoded in the EA as a universal default.

### 3.3 Account facts versus symbol specification

Do not overload `AccountProfile` with symbol-specific properties. Proposed separation:
- `BrokerIdentity`: company/server identity and account type labels.
- `BrokerTimePolicy`: server-to-UTC conversion metadata and validity.
- `AccountProfile`: currency, trade mode, margin mode, leverage and account capability status.
- `SymbolTradingSpec`: symbol, digits, point, tick size/value, contract size, volume min/max/step, calculation/trading modes and specification status.
- `BrokerSessionSchedule`: regular weekly trade sessions and dated exceptions.
- `ClockSnapshot`: raw server timestamp, resolved UTC timestamp if known, trading-day key if resolved, session status and confidence/source version.

These are proposed contracts; exact field names/types are subject to implementation review. They do not amend `Types.mqh` until the Owner approves the design and the implementation PR is opened.

### 3.4 Netting ownership and managed-symbol continuity — F-01 / A12 (APPROVED 2026-12-25)

At initialization, read and validate the MT5 account margin mode and classify the position-accounting model. Preserve `ACCOUNT_MARGIN_MODE_RETAIL_HEDGING` behavior unchanged. Apply exclusive symbol ownership to netting modes (`ACCOUNT_MARGIN_MODE_RETAIL_NETTING` and `ACCOUNT_MARGIN_MODE_EXCHANGE`): each managed symbol must be exclusively controlled by GoldScalper; manual trades and other EAs must not share a managed symbol.

Before resuming an existing managed position, reconstruct and validate ownership continuity from its stable `POSITION_IDENTIFIER` and relevant deal history. A Magic Number is a transaction attribution field, not sufficient proof of exclusive ownership of aggregate netting volume. Maintain the ownership ledger against stable position identifiers and monitor every external trade transaction affecting a managed netting symbol.

Ownership states must distinguish at least EXCLUSIVE, MIXED and UNKNOWN. If an external manual/other-EA transaction affects a managed netting symbol, or history cannot establish continuity, mark that symbol MIXED/UNKNOWN. Then block new exposure and pending fills for that symbol; do not close, partially close, reverse, or modify the aggregate position; do not calculate an assumed GoldScalper-owned sub-volume; preserve existing broker-side protective orders without modification; emit a critical diagnostic naming the symbol and ownership failure; and require Owner/operator intervention. This ownership guard takes precedence over any accounting-based close disposition.

Recovery is permitted only after the symbol is flat and exclusive GoldScalper ownership has been re-established and validated. Never silently apply hedging-style volume ownership assumptions to a netting position.

## 4. Clock source and deterministic time normalization

### 4.1 Authoritative event timestamp

For decisions triggered by market ticks, capture `TimeCurrent()` once at the beginning of `OnTick()` and pass the immutable snapshot to downstream modules. Do not let each module independently call local/system time.

`TimeCurrent()` represents the last known trade-server quote time and is suitable as the event timestamp in `OnTick()`. If no new quote arrives, it may remain unchanged; therefore rollover processing is triggered on the first subsequent event/tick whose resolved trading-day key differs, not on an assumed exact wall-clock callback.

Do not use `TimeLocal()` for strategy decisions. Do not use `TimeGMT()` as a broker-to-UTC conversion source in Strategy Tester: tester time simulation does not provide a reliable independent local-clock offset. `TimeTradeServer()` may be exposed for diagnostics, but it must not silently become a second decision clock.

### 4.2 Server-to-UTC conversion

A server timestamp can be converted to UTC only when the matched broker time policy provides an unambiguous offset/rule for that timestamp's historical date.

The conversion must:
- Apply the policy valid at the timestamp, not today's offset.
- Handle server DST transitions and repeated/skipped local times explicitly.
- Reject ambiguous/nonexistent conversions unless the profile policy defines an unambiguous resolution.
- Carry the profile key/version used for conversion.
- Return UNKNOWN rather than guessing when no valid policy exists.

For Strategy Tester, use the historical `TimeCurrent()` stream plus the same versioned broker time policy used for live processing. The conversion must be deterministic for a given event timestamp and policy version.

### 4.3 Trading-day identity — G-02 (APPROVED AND INCORPORATED, 2026-12-24)

The code must not equate broker server midnight, UTC midnight, swap rollover, and EA trading-day rollover. They are separate concepts.

**Owner-approved policy:**
- Trading-day calendar basis: UTC.
- Boundary: **00:00:00 UTC**, inclusive for the new UTC calendar date.
- Trading-day key: UTC calendar date.
- Broker server timestamps are normalized only through an explicit, versioned, validated broker time policy covering the historical event date, including DST/offset transitions. Broker/server names and the operator computer timezone are not evidence of an offset.
- If the required time policy is missing, stale, conflicting or ambiguous, UTC conversion and day identity return `UNKNOWN`; do not substitute Exness or another broker's profile. Block new exposure depending on the unresolved day identity and preserve safe protective management of existing EA-owned positions.
- Broker swap rollover is separate and must not reset daily counters, release `DAILY_LOCK`, or change the EA trading-day key.
- Capture `TimeCurrent()` once per tick as the authoritative market-event timestamp. In Strategy Tester, the same historical server-time stream and same versioned profile must produce deterministic UTC/day-key results. Do not use `TimeGMT()` to derive historical server offset in tester.

Rollover event contract:
1. Compute the current trading-day key from the immutable clock snapshot.
2. Compare it with the last committed key.
3. Emit exactly one `DAY_ROLLOVER` event for each newly observed key.
4. If multiple days were missed while the terminal was offline, record the gap; do not fabricate intermediate equity snapshots or repeated daily resets.
5. Resume from persisted state only when its schema/version and source identity are valid; otherwise surface a recovery-required state.
6. Equity baseline and cash-flow treatment remain governed by G-09; G-02 does not decide deposits, withdrawals, credits or balance adjustments.

## 5. Session schedule and spread/margin inputs — G-06

### 5.1 London and New York sessions — APPROVED AND INCORPORATED

| Session | Timezone identifier | Approved local interval |
|---|---|---|
| London | `Europe/London` | 08:00 inclusive to 17:00 exclusive |
| New York | `America/New_York` | 08:00 inclusive to 17:00 exclusive |

The eligible strategy window is the union of both sessions. Session start is inclusive and end is exclusive. London and New York DST rules are resolved independently using date-aware, versioned timezone transition rules. The combined session state remains `ACTIVE` while either session is active. Session-end pending cancellation occurs only when the union changes from `ACTIVE` to `OFF`.

`SESSION_OFF` blocks new exposure and applies the pending-cancellation policy. It does not close or block protective management of existing positions.

### 5.2 Timezone-rule implementation

MQL5 runtime account APIs do not provide a complete IANA timezone database. The implementation must therefore use an explicit, versioned timezone-rule source suitable for both live terminal and Strategy Tester.

Acceptable design options for later implementation review:
1. A generated MQL5 transition table checked into source, with source URL/version/date and reproducible generator.
2. A versioned data file distributed with the EA, with strict schema validation, checksum and tester-file handling.

Do not rely on the Windows machine's current timezone configuration to reproduce historical London/New York DST transitions. Tests must use fixed expected UTC transition instants and must not depend on the operator computer's locale.

### 5.3 Spread measurement — APPROVED AND INCORPORATED

The discovery layer supplies Bid, Ask, `SYMBOL_POINT`, `SYMBOL_TRADE_TICK_SIZE`, symbol quote currency, and the approved ATR snapshot when available.

Approved measurements:
- `spread_price = Ask - Bid` in the active symbol's quote-price units.
- Absolute spread cap: **0.30 USD per troy ounce** for every supported gold symbol after normalization of both quote currency and price-mass unit.
- The versioned symbol profile must state quote currency and the mass unit represented by one quoted price unit. Do not infer price-mass units from symbol name, display name or contract size.
- Normalize by `spread_USD_per_troy_ounce = spread_quote_per_mass_unit × mass_units_per_troy_ounce × USD_per_quote_currency`. For USD/gram, use 31.1034768 grams per troy ounce; USD 0.30/gram is approximately USD 9.331/oz and fails the USD 0.30/oz cap.
- Derive native `spread_points = (Ask - Bid) / SYMBOL_POINT` from the active symbol. The absolute acceptance comparison is performed only in the normalized domain: `spread_USD_per_troy_ounce <= 0.30`. Never divide a USD/oz value directly by the symbol's native `SYMBOL_POINT`. If a points equivalent of the normalized cap is needed for telemetry, first convert USD/oz back into the active symbol's native quote-price unit using the inverse of the validated quote-currency and mass-unit conversions, then divide that native price amount by `SYMBOL_POINT`. Validate positive `SYMBOL_POINT` and `SYMBOL_TRADE_TICK_SIZE`.
- `spread_atr_ratio = spread_price / ATR_M5`; maximum **0.25**, inclusive (`<=`), only when the G-01 ATR M5 definition and runtime ATR are valid. Both absolute and relative caps must pass.
- Validate positive `SYMBOL_POINT` and `SYMBOL_TRADE_TICK_SIZE`. If quote currency, mass unit, mass conversion, FX conversion or symbol metadata is unknown/stale/invalid/conflicting, return `UNKNOWN` and block new exposure.

If G-01 ATR definition/runtime value is missing or invalid, the relative spread gate returns `UNKNOWN` and blocks new exposure; no absolute-only fallback is allowed. This policy does not change G-01's ownership of ATR timeframe/period/calculation.

### 5.4 Margin measurement — APPROVED AND INCORPORATED

B1 supplies account and symbol facts. The projected margin decision evaluates each exact candidate exposure request, including OP1 and each OP2/OP3 fill attempt.

The controlling metric is `MqlTradeCheckResult.margin_level`, the projected margin level after the candidate trade operation. The minimum is **300%**, with equality accepted: allow exposure only when the validated `margin_level >= 300.0`.

Run `OrderCheck()` against the exact candidate request. The pre-check passes only when `OrderCheck()==true` and `MqlTradeCheckResult.retcode == 0`; a false return or any non-zero retcode is invalid/UNKNOWN and blocks new exposure. Require finite `margin_level >= 300.0`. The `margin` field is not a substitute for `margin_level`: `margin == 0` never bypasses the 300% threshold; a finite level below 300 (including 0) fails, and a non-finite/unavailable level is UNKNOWN. `OrderCheck()==true` alone does not guarantee execution; actual server response handling and G-20 retry/partial-fill mechanics remain separate.

Safe protective management of existing EA-owned positions must continue when new exposure is blocked.

## 6. Weekly market-break schedule and daily flatten inputs — G-21 (A09, amended by A11)

### 6.1 Pre-break entry-block and flatten trigger

- `PRE_BREAK_ENTRY_BLOCK`: starts at the earlier of Friday **19:00 UTC** or 60 minutes before the validated close of the final eligible trading session preceding a weekly interruption. From this earlier time, block new OP1 entries and every pending OP2/OP3 fill.
- `PRE_BREAK_PENDING_CANCEL`: cancel GoldScalper virtual pending OP2/OP3 at that same earlier trigger; cancellation is processed before any same-tick fill.
- `PRE_BREAK_FLATTEN`: close only GoldScalper-owned positions on the active managed symbol **60 minutes before the validated final-session close**. Use Magic Number/ownership key and symbol; never close manual trades or another EA's positions.
- Examples: Friday close 18:45 UTC => trigger 17:45 UTC; Friday close 20:00 UTC => trigger 19:00 UTC; Friday close 21:58 UTC => trigger 19:00 UTC and flatten at 20:58 UTC.

### 6.2 Weekend, Friday CLOSED and dated early-close schedules

Resolve the final eligible session before the validated weekly interruption from active broker/symbol regular weekly session metadata plus dated, sourced, versioned and validated exceptions.

- If Friday is CLOSED and the validated schedule identifies Thursday as the final session before the extended break, derive the trigger from Thursday's actual validated close; do not wait until Friday 19:00 UTC.
- Apply the same rule to any validated early-close day that becomes the last session before the interruption.
- Regular weekly metadata alone does not prove an individual holiday or early close. Each dated override must include broker/profile key, symbol, trading date, CLOSED/open/close status, source, publication timestamp, version and validity.
- If Friday or the preceding session schedule is missing, stale, partial, conflicting or ambiguous, mark the schedule UNKNOWN, block new entries and pending fills, preserve protective management, and emit a critical diagnostic. Never fabricate a close time or emergency flatten.
- A continuous/24-7 symbol with no weekly interruption has no inferred close or weekly flatten trigger. Mark policy UNKNOWN / OWNER POLICY REQUIRED, block new exposure and fills that depend on this policy, and keep protective management active pending a separate Owner decision.

### 6.3 Block lifetime and release

The pre-break block remains active throughout the validated interruption. Release it only when the next validated weekly trading session opens. London/New York session eligibility remains an independent mandatory gate.

### 6.4 Trading-session weekdays

London and New York session windows are eligible Monday through Friday in each named timezone's own local calendar. Saturday and Sunday are ineligible even when a broker symbol reports a Sunday opening session. The windows remain a union, start-inclusive/end-exclusive, with independent versioned DST rules.

### 6.5 DAILY_LOCK disposition and ownership precedence — G-21 / A12

For a GoldScalper OP whose ownership is verified under F-01, `DAILY_FLATTEN` evaluates whole-OP lifecycle net P/L as defined in §6.6. Close when whole-OP net P/L is strictly below zero or UNKNOWN. Do not close when it is zero or positive under the losing-OP rule.

F-01 MIXED/UNKNOWN ownership has precedence over the accounting disposition: do not close, partially close, reverse or modify an aggregate netting position with MIXED/UNKNOWN ownership, even if its accounting result is UNKNOWN. Preserve broker-side protective orders unchanged and require Owner/operator intervention.

G-09 remains responsible for deposits, withdrawals, credits, balance adjustments and equity-baseline treatment.

### 6.6 Whole-OP lifecycle P/L reconstruction — F-02 / A12 (APPROVED 2026-12-25)

Use stable `POSITION_IDENTIFIER` / `DEAL_POSITION_ID` values and an explicit, unique OP-to-position mapping. Reconstruct the complete OP lifecycle:

`Whole OP Net P/L = Realized Trade P/L + Remaining Floating P/L + Realized Swap + Current Position Swap + Attributable Commissions + Attributable Fees`

- **Realized trade P/L:** sum broker-reported realized profit/loss from all partial exits and other exit deals mapped to the OP, including all exited portions.
- **Remaining floating P/L:** include the current floating profit/loss of the remaining open volume.
- **Realized swap:** include swap already realized on deals for exited volume.
- **Current position swap:** include the current swap on the remaining open position only. Keep this separate from realized swap so the same swap is not counted twice.
- **Commissions and fees:** include attributable entry and exit commissions/fees already charged, including partial exits. Count each deal component exactly once.
- Preserve broker-reported signs. Do not include hypothetical future closing costs.

If deal history is incomplete, the OP-to-position mapping is ambiguous/non-unique, or any commission, fee or swap cannot be attributed reliably, classify the whole-OP result as UNKNOWN. Do not substitute remaining-volume P/L. Apply the F-02 UNKNOWN=CLOSE disposition only when F-01 ownership is verified; F-01 MIXED/UNKNOWN ownership protection takes precedence.

Required arithmetic fixture: realized partial-exit P/L +100, remaining floating P/L -80, realized swap -2 and attributable commissions/fees -15 must yield whole-OP net P/L **+3**, not -97.

### 6.7 Owner approval and source references

The 2026-12-25 F-01/F-02 decisions are recorded in ADR-002-A12 and incorporated in ADR-002 §5.5/§11–§13. A11 remains preserved historical evidence for its 2026-12-24 approvals; A12 is the current detailed authority for F-01 netting ownership and F-02 whole-OP accounting. Regular sessions are sourced from `SymbolInfoSessionTrade()`; dated holiday/early-close exceptions require independently validated profile data.
## 7. Proposed module boundaries and APIs

Names below are illustrative contracts for design review, not existing functions and not final public API names.

| Module | Proposed responsibility | Must not own |
|---|---|---|
| `BrokerIdentity.mqh` | Read raw runtime broker/account identity | Timezone inference, risk, orders |
| `BrokerProfile.mqh` | Resolve identity to versioned broker/time/schedule policy | Invent unknown offsets or trade rules |
| `AccountProfile.mqh` | Read account and symbol capabilities into validated snapshots | Lot/risk approval |
| `Clock.mqh` | Capture event timestamp; normalize server time; produce trading-day/session/close-time snapshots | Entry, risk, flatten execution |
| `SessionFilter.mqh` (B5) | Apply approved session eligibility to entry/pending behavior | Position close decisions |
| `SpreadFilter.mqh` (B5) | Apply approved spread threshold | Signal decisions |
| `RiskGate.mqh` (B5) | Aggregate entry/fill guards including projected margin | Block protective close/modify |
| `ExitManager.mqh` (B6) | Apply approved Friday/daily flatten and protective management | New-entry authorization |

Suggested read-only interface surface:
- `GS_ReadBrokerIdentity(...)`
- `GS_ResolveBrokerProfile(...)`
- `GS_ReadAccountSnapshot(...)`
- `GS_ReadSymbolTradingSpec(...)`
- `GS_CaptureClockSnapshot(...)`
- `GS_ResolveUtc(...)`
- `GS_GetTradingDayKey(...)`
- `GS_GetSymbolSessionSchedule(...)`
- `GS_GetFridayClose(...)`

All functions returning time/session facts should return an explicit status (`OK`, `UNKNOWN`, `INVALID`, `STALE`) plus provenance/version. Empty or zero values must not ambiguously mean both “valid zero” and “not available”.

## 8. Event ordering and state behavior

B1 does not change the ADR-002 T0–T6 order. It supplies the immutable snapshot consumed by the dispatcher.

At the beginning of each tick:
1. Capture server event timestamp once.
2. Capture bid/ask and symbol/account snapshot required by downstream modules.
3. Resolve broker profile and UTC status.
4. Resolve trading-day key, session state and relevant market schedule if possible.
5. Pass the immutable snapshot to downstream decision modules.
6. Process day rollover once when a new valid trading-day key is observed.

If time/profile resolution is UNKNOWN:
- Do not create a guessed trading-day key.
- Do not silently release DAILY_LOCK.
- Do not claim SESSION_ACTIVE or that a Friday close is known.
- Block new entry/pending eligibility in dependent B5 modules.
- Continue protective position-management paths.

## 9. Acceptance and test plan

### 9.1 Identity/account tests

| ID | Test | Expected |
|---|---|---|
| B1-ID-01 | Read company/server/currency/trade mode | Exact runtime values returned; no hardcoded identity |
| B1-ID-02 | Known profile match | Correct profile key/version |
| B1-ID-03 | Unknown server | PROFILE_UNKNOWN; no guessed timezone |
| B1-ID-04 | Partial/missing identity | PROFILE_PARTIAL/INVALID and explicit diagnostic |
| B1-ID-05 | Account vs symbol properties | Stored in separate structures |
| B1-ID-06 | Invalid volume/tick specification | Symbol snapshot INVALID; no downstream assumption |

### 9.2 Clock/rollover tests

| ID | Test | Expected |
|---|---|---|
| B1-TM-01 | Event immediately before approved boundary | Previous trading-day key |
| B1-TM-02 | Event exactly at approved boundary | New key according to approved inclusivity |
| B1-TM-03 | Event immediately after boundary | New trading-day key |
| B1-TM-04 | Multiple ticks with same key | Exactly one rollover |
| B1-TM-05 | Terminal restart with valid persisted key | No duplicate reset |
| B1-TM-06 | Multiple missed days | Gap recorded; no fabricated daily snapshots |
| B1-TM-07 | Unknown broker time policy | UTC/trading-day unresolved |
| B1-TM-08 | Live vs tester replay of same server timestamps and policy version | Identical normalized UTC/day keys |

### 9.3 Session/DST tests

| ID | Test | Expected |
|---|---|---|
| B1-SE-01 | London winter transition | Correct versioned UTC mapping |
| B1-SE-02 | London summer transition | Correct versioned UTC mapping |
| B1-SE-03 | New York winter transition | Correct versioned UTC mapping |
| B1-SE-04 | New York summer transition | Correct versioned UTC mapping |
| B1-SE-05 | Weeks where London/NY DST change dates differ | Both windows independently correct |
| B1-SE-06 | London/NY overlap | One deterministic combined state, no duplicate activation |
| B1-SE-07 | Inclusive start/exclusive end boundary | Exact approved result |
| B1-SE-08 | DST repeated/nonexistent local time | Deterministic policy or UNKNOWN; never guess |

### 9.4 Spread/margin input and Friday schedule tests

| ID | Test | Expected |
|---|---|---|
| B1-RM-01 | Spread points calculation | Exact from Bid/Ask/Point |
| B1-RM-02 | Spread/ATR ratio | Exact only with valid approved ATR input |
| B1-RM-03 | Invalid ATR or point | UNKNOWN; no false PASS |
| B1-RM-04 | OrderCheck projected margin fields | Correct raw values surfaced; exposure accepted only when validated projected margin_level >= 300.0%; invalid result => UNKNOWN/block |
| B1-FR-01 | Regular Friday session schedule | Correct symbol close timestamp |
| B1-FR-02 | Multiple Friday sessions | Correct final relevant close |
| B1-FR-03 | Holiday/early-close override | Override supersedes regular weekly schedule |
| B1-FR-04 | Missing/expired schedule | UNKNOWN; new entries blocked; protection retained |
| B1-FR-05 | Friday entry-block boundary | Exact approved event emitted once |
| B1-FR-06 | Pending-cancel timing | Exactly follows Owner-approved option |
| B1-FR-07 | Flatten offset | Exact approved interval before resolved close |
| B1-FR-08 | Position ownership filter | Only Owner-approved position scope is targeted |
| B1-DL-01 | Whole-OP net P/L below zero | Close only when F-01 ownership is verified |
| B1-DL-02 | Whole-OP net P/L equal to zero | Do not close under losing-OP rule |
| B1-DL-03 | Whole-OP accounting UNKNOWN | Close only when ownership is verified; F-01 MIXED/UNKNOWN ownership guard prohibits aggregate modification |
| F01-AC01 | Hedging account | Existing hedging-account behavior is unchanged |
| F01-AC02 | Netting account | Each managed symbol requires exclusive GoldScalper ownership |
| F01-AC03 | Existing position at initialization | Resume only when stable identifier and deal-history continuity verify ownership |
| F01-AC04 | Manual transaction on managed netting symbol | Ownership becomes MIXED/UNKNOWN; symbol exposure/fills blocked |
| F01-AC05 | Other-EA transaction on managed netting symbol | Same MIXED/UNKNOWN protection as manual transaction |
| F01-AC06 | MIXED/UNKNOWN ownership | Block new exposure and pending fills for affected symbol |
| F01-AC07 | MIXED/UNKNOWN aggregate position | Never automatically close, partially close, reverse or modify aggregate position |
| F01-AC08 | Broker-side protective order exists | Preserve existing protective orders without modification |
| F01-AC09 | Ownership failure diagnostic | Critical diagnostic identifies affected symbol and ownership failure |
| F01-AC10 | Recovery after ownership failure | Resume only after symbol is flat and exclusive ownership is re-established and validated |
| F02-AC01 | Realized partial exits | Include realized P/L from every partial exit in the OP lifecycle |
| F02-AC02 | Remaining open volume | Include current floating P/L |
| F02-AC03 | Swap accounting | Include realized swap and current remaining-position swap without duplication |
| F02-AC04 | Entry/partial-exit costs | Include attributable entry and exit commissions/fees already charged |
| F02-AC05 | Component uniqueness | Count every commission, fee and swap component exactly once |
| F02-AC06 | Lifecycle identity | Require stable position identifier and explicit unique OP mapping |
| F02-AC07 | Incomplete deal history | Classify whole-OP result as UNKNOWN |
| F02-AC08 | Unassignable/ambiguous cost | Classify whole-OP result as UNKNOWN |
| F02-AC09 | Future close cost | Exclude hypothetical future closing costs |
| F02-AC10 | Negative/zero/positive whole-OP P/L | Negative closes; zero and positive do not close under losing-OP rule |
| F02-AC11 | Accounting UNKNOWN | Close during DAILY_FLATTEN only when F-01 ownership is verified |
| F02-AC12 | +100 / -80 / -2 / -15 fixture | Whole-OP net P/L is +3, not -97 |

### 9.5 Evidence requirements

For acceptance, record:
- Exact repository commit SHA and source-file SHA-256.
- Terminal and MetaEditor build.
- Runtime company/server labels (redact account number and personal data).
- Broker profile key/version and timezone-rule source/version.
- Symbol specification and session metadata snapshot.
- Test inputs, exact event timestamps and expected/actual outputs.
- Strategy Tester settings and history source for replay tests.
- Logs and test result for every acceptance ID.

CI/Python tests, MetaEditor compilation, MT5 live smoke tests and Strategy Tester evidence remain separate evidence types.

## 10. Owner decisions and current disposition

### G-02 / G-06 / G-21 — Owner decisions incorporated through A09/A10/A11 (APPROVED, 2026-12-24)

| Finding / decision | Incorporated disposition |
|---|---|
| G-21 / A11 | OP1 entries and pending fills block at the earlier of Friday 19:00 UTC or 60 minutes before the validated final session close before a weekly interruption; pending OP2/OP3 cancel before same-tick fill. |
| G-21 / A11 | Friday CLOSED, dated holidays and early closes use the final validated preceding session. Continuous symbols without a weekly break require separate Owner policy; unknown schedules block dependent exposure/fills. |
| F-03 / G-06/G-21 / A11 | London/New York sessions are Monday–Friday in each timezone's local calendar; weekly block remains until the next validated weekly session opens; ordinary session gate remains mandatory. |
| F-06 / G-21 / A11 — HISTORICAL DISPOSITION, REFINED BY A12 | A11 recorded the DAILY_FLATTEN disposition for net-loss or UNKNOWN results. For current PR #8 F-02 accounting, A12 supersedes/refines the earlier accounting basis with the whole-OP lifecycle formula below; A11 remains unchanged historical evidence. |
| F-07 / G-06 engineering validation | OrderCheck must return true and retcode 0; margin_level is the controlling metric, finite and >= 300%. margin == 0 does not bypass the threshold. |
| F-08 / G-06 / A11 | All gold spread values are normalized by quote currency and mass unit to USD per troy ounce; missing/invalid metadata is UNKNOWN and blocks exposure. |

### F-01 / F-02 — Owner decisions incorporated through ADR-002-A12 (APPROVED, 2026-12-25)

| Finding / decision | Incorporated disposition |
|---|---|
| F-01 / A12 | Netting accounts require exclusive GoldScalper ownership per managed symbol; MIXED/UNKNOWN ownership blocks exposure/fills, prohibits aggregate close/modify, preserves broker-side protection and requires flat-symbol recovery. Hedging behavior is unchanged. |
| F-02 / A12 | DAILY_FLATTEN uses the Whole OP Net P/L formula in ADR-002 §5.5: realized trade P/L + remaining floating P/L + realized swap + current position swap + attributable commissions + attributable fees. Realized partial exits and realized swap are mandatory components; every component is counted exactly once. Incomplete/ambiguous accounting is UNKNOWN. F-01 ownership precedence remains controlling. |

G-01 remains independently OPEN and gates activation of the ATR-relative spread test. Added acceptance cases are specified in ADR-002-A11 §6. No source implementation is authorized until Audit Chat has reviewed the exact documentation HEAD, the Project Owner has accepted/merged the documentation PR, and the B1 implementation plan is reconciled.

### 10.1 Remaining prerequisites

- G-01 ATR M5 definition and runtime validity contract remain OPEN and block activation of the relative spread filter.
- F-07 requires tests for retcode non-zero, margin_level below/at/above 300, zero margin (no bypass), and missing/non-finite margin_level.
- Independent re-audit of final exact HEAD, CI and governance checks remain mandatory.
## 11. Document and source-of-truth impact

After Owner approval, update in one bounded documentation change:
1. `docs/decisions/strategy-decision-register.md`: exact G-02/G-06/G-21 text, status, approval date and ADR references.
2. `docs/adr-002-alur-logika.md`: normative sections for day boundary, session policy, spread/margin units, Friday entry block, pending cancellation, close-time source, flatten scope/offset and losing-OP basis; add a dated amendment-history entry.
3. `docs/amendments/`: preserve this proposal and add a dated Owner decision record/addendum; do not overwrite historical A04.
4. `docs/open-items.md`: update only the index summary.
5. `docs/coding/implementation-roadmap.md`: keep B1 prerequisites aligned; do not mark B1 complete.
6. `docs/parameters.md` and `docs/parameter-inventory.md`: update only if the approved decision creates a new runtime policy parameter; do not alter the locked inventory v0.1 baseline.
7. `docs/csv-schema.md`: no change unless telemetry fields are separately approved.

Only after this documentation decision PR is accepted should the implementation branch `build/b1-account-clock` be created from the agreed base and source work begin.

## 12. Official API references

- MQL5 `AccountInfoString`: https://www.mql5.com/en/docs/account/accountinfostring
- MQL5 `AccountInfoInteger`: https://www.mql5.com/en/docs/account/accountinfointeger
- MQL5 `SymbolInfoDouble`: https://www.mql5.com/en/docs/marketinformation/symbolinfodouble
- MQL5 `SymbolInfoSessionTrade`: https://www.mql5.com/en/docs/marketinformation/symbolinfosessiontrade
- MQL5 `TimeCurrent`: https://www.mql5.com/en/docs/dateandtime/timecurrent
- MQL5 `TimeGMT`: https://www.mql5.com/en/docs/dateandtime/timegmt
- MQL5 `OrderCheck`: https://www.mql5.com/en/docs/trading/ordercheck

---

**Current disposition:** B1 engineering design drafted. G-02, G-06 and G-21 are APPROVED AND INCORPORATED; F-01/F-02 are APPROVED AND INCORPORATED through A12. G-01 remains OPEN and gates activation of ATR-relative spread policy. No broker-specific identity value is committed as a constant. No MQL5 source, parameter, CSV schema or unapproved strategy default has been changed.


## 13. Evidence-based refinement for the Exness development baseline

**Added:** 2026-12-24  
**Supersedes:** any earlier wording in this proposal that could be read as Exness server time following a seasonal UTC offset.

### 13.1 Exness server time is not the Exness swap-rollover clock

The current Exness Help Center states that MetaTrader trading servers use **GMT+0 / UTC+0** and that the platform timezone is synchronized to Exness trading servers. The instrument-trading-hours page likewise states that Exness trading servers follow UTC+0.

Exness separately states that its spot rollover period usually occurs at:
- 21:00 UTC+0 in summer.
- 22:00 UTC+0 in winter.

These are rollover/liquidity/swap times, not a change to the server timezone and not the EA trading-day boundary. Gold (XAUUSD) is usually closed during the forex rollover period, although liquidity may be thinner around it.

Sources:
- Exness Help Center, “What is the default timezone set for MetaTrader?” (updated 22 August 2026): https://get.exness.help/hc/en-us/articles/360014390760-What-is-the-default-timezone-set-for-MetaTrader
- Exness Help Center, “Instrument trading hours” (updated 14 December 2026): https://get.exness.help/hc/en-us/articles/4405235684498-Instrument-trading-hours
- Exness Help Center, “Holiday trading hours” (updated 21 December 2026): https://get.exness.help/hc/en-us/articles/17923046759836-Holiday-trading-hours

For the Exness development profile, the proposed server-time policy is therefore **fixed UTC+0**, not UTC+0/UTC+3 seasonal switching. The local smoke-test comparison may expect the runtime identity to show company “Exness” and server “Exness-MT5Trial17”, but those literal strings are not required in committed source, constants, or fixtures. The EA reads actual values at runtime. A server name alone must never be used to infer timezone.

### 13.2 G-02 — Owner-approved decision (APPROVED AND INCORPORATED 2026-12-24)

1. Trading-day calendar basis is UTC; the EA trading day changes at **00:00:00 UTC**, inclusive for the new UTC calendar date.
2. The broker server timestamp is normalized to UTC only through an explicit, validated, versioned profile that covers the historical event date, including DST/offset transitions. The Exness UTC+0 policy is one sample profile only, not a universal default.
3. Swap rollover is distinct from EA trading-day rollover and must not reset daily counters, release `DAILY_LOCK`, or change the trading-day key.
4. Capture `TimeCurrent()` once per tick as the authoritative market-event timestamp. When the time profile is missing, stale, conflicting or ambiguous, day identity is `UNKNOWN`; no substitute profile may be guessed. Safe protective management of existing EA-owned positions continues.
5. In Strategy Tester, the same historical server-time series and same versioned profile must produce deterministic UTC/day-key results. `TimeGMT()` must not be used to derive historical server offset in tester.

G-09 remains responsible for deposit, withdrawal, credit, balance-adjustment and day-start/lifetime equity treatment.

### 13.3 G-06 — Owner-approved decision (APPROVED AND INCORPORATED via A10/A11, 2026-12-24)

**Approved session policy:**
- London: 08:00 inclusive to 17:00 exclusive, `Europe/London`.
- New York: 08:00 inclusive to 17:00 exclusive, `America/New_York`.
- Each session is eligible Monday–Friday in its own named timezone's local calendar. Saturday and Sunday are ineligible even when the broker symbol reports a Sunday opening session.
- Entry eligibility is the union of both sessions, with independent versioned DST rules. The union is ACTIVE while either window is active; session-end pending cancellation occurs only on ACTIVE -> OFF.
- SESSION_OFF blocks new exposure and applies approved pending-cancellation behavior; it does not close or block protective management of existing positions.

**Approved spread policy:**
- Absolute cap: 0.30 USD per troy ounce for every supported gold symbol after quote-currency and price-mass-unit normalization; equality accepted.
- A validated symbol profile must state quote currency and mass unit represented by one quoted price unit. Never infer unit from symbol/display name or contract size.
- Normalize using `spread_USD_per_troy_ounce = spread_quote_per_mass_unit × mass_units_per_troy_ounce × USD_per_quote_currency`. For USD/gram use 31.1034768 grams per troy ounce; USD 0.30/gram is approximately USD 9.331/oz and breaches the cap.
- Derive point counts only after normalization from active valid `SYMBOL_POINT`; validate `SYMBOL_TRADE_TICK_SIZE`. Unknown/stale/invalid currency, mass unit, conversion, point or tick metadata => UNKNOWN and block new exposure.
- Relative spread maximum remains `(Ask-Bid)/ATR_M5 <= 0.25`, inclusive, only when G-01 ATR M5 definition and runtime value are approved/valid. Both absolute and relative caps must pass; no absolute-only fallback.

**Approved margin metric and threshold:**
- Projected `MqlTradeCheckResult.margin_level >= 300.0` percent, equality accepted, after `OrderCheck()` on the exact candidate request.
- Pre-check passes only if `OrderCheck()==true` and `MqlTradeCheckResult.retcode == 0`; a false return or non-zero retcode blocks new exposure as UNKNOWN.
- Require finite margin_level >=300.0. `margin == 0` does not bypass the margin_level threshold; finite margin_level below 300 fails and missing/non-finite value is UNKNOWN.
- OrderCheck success is not a guarantee of execution. B6 remains responsible for actual server execution response and recovery.

G-06 is APPROVED AND INCORPORATED through A10/A11. G-01 remains independently OPEN and gates activation of the relative ATR spread test. G-20 continues to own retry/defer/skip and partial-fill policy.

### 13.4 G-21 — Owner-approved decision (APPROVED AND INCORPORATED; A09 amended by A11, 2026-12-24)

1. Keep Friday entry block **19:00 UTC** as the latest fixed Friday boundary.
2. Resolve the final eligible trading-session close immediately before a validated weekly interruption, including the normal weekend or a dated holiday/early-close extension.
3. The pre-break entry-block trigger is the earlier of Friday 19:00 UTC or 60 minutes before that validated final-session close. From that earlier trigger, block all OP1 new entries and all pending OP2/OP3 fills; cancel virtual pending OP2/OP3 before same-tick fill evaluation.
4. Flatten only GoldScalper-owned positions on the active managed symbol, identified by Magic Number/ownership key and symbol, **60 minutes before the validated final-session close**. Do not close manual positions or positions belonging to another EA.
5. If Friday is CLOSED and Thursday is the final eligible session before an extended break, use Thursday's validated close; do not wait until Friday 19:00 UTC.
6. Keep the pre-break block active throughout the interruption. Release only at the next validated weekly trading-session open; the ordinary London/New York session gate must still pass.
7. A continuous/24-7 symbol with no weekly interruption has no inferred weekly flatten time. Mark weekly-break policy UNKNOWN / OWNER POLICY REQUIRED; block exposure/fills that depend on this policy and preserve safe protective management until a separate Owner decision.
8. Missing, stale, partial, conflicting or ambiguous schedule/exception data => UNKNOWN: block new entries and pending fills, preserve protective management, emit a critical diagnostic, and never invent a close time or emergency flatten.
9. During DAILY_FLATTEN, close a position when reconstructed per-position net P/L is strictly below zero OR UNKNOWN. Net P/L equal to or above zero is not closed by this losing-OP rule.
10. Reconstruct from current floating position profit, current position swap and attributable commissions/fees already charged and linked by stable `POSITION_IDENTIFIER` / `DEAL_POSITION_ID`. Include recorded entry and partial-exit costs, preserve broker-reported signs, and exclude hypothetical future close costs. Incomplete history or unassignable costs produce UNKNOWN and the position is closed.
11. G-09 remains responsible for deposits, withdrawals, credits, balance adjustments and day-start/lifetime equity baseline treatment.

### 13.5 Remaining independent strategy input

G-01 ATR M5 definition and runtime validity remain OPEN. Until G-01 is approved and a valid ATR M5 value is available, the relative spread test returns UNKNOWN and blocks new exposure. No absolute-only fallback is permitted.

### 13.6 Supersession and approval boundary

A09 records G-02 and the initial G-21 policy; A10 completes G-06 numeric/session/spread/margin baselines; A11 amends G-21 for weekly-break/holiday/DAILY_LOCK handling and G-06 for weekday eligibility and all-gold USD/troy-ounce normalization. G-01 remains independently OPEN and does not reopen G-06. B1 source implementation may proceed only after Audit Chat has reviewed the exact documentation HEAD, the Project Owner has accepted/merged the documentation PR, and the implementation plan is reconciled to the final ADR/spec.