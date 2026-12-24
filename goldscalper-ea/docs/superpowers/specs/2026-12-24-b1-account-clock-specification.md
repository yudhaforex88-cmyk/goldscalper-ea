# B1 Account & Clock Engine — Technical Specification Proposal

**Document ID:** GS-B1-SPEC-2026-12-24  
**Status:** DRAFT / PROPOSED — OWNER DECISIONS REQUIRED  
**Baseline repository:** `yudhaforex88-cmyk/goldscalper-ea`  
**Baseline branch:** `docs/g22-document-control`  
**Baseline HEAD:** `3d7bf1c193992c21afb48b4eb1d128478646c29a2dfaacd7894ce3d0964f90ac`  
**Working branch:** `docs/b1-account-clock-design`  
**Normative authority:** `docs/adr-002-alur-logika.md` and the Owner decision register  
**Purpose:** define the B1 engineering design and make G-02, G-06 and G-21 decision requirements explicit before implementation.

> This document records G-02, G-06, and G-21 as Owner-approved and incorporated through ADR-002-A09/A10 (2026-12-24). G-01 remains independently OPEN and gates activation of the relative ATR spread test. These approvals do not change CSV schema or authorize source implementation before the documentation decision PR is accepted/merged and the B1 implementation plan is reconciled.

> **Approved architecture overlay — ARCH-01/A08 (2026-12-24):** GoldScalper EA ditujukan untuk broker MT5 yang didukung melalui profil/adaptor tervalidasi. Exness hanya sampel pengembangan/pengujian; Exness UTC+0, rollover, holiday schedule, nama server, dan karakteristik XAUUSD tidak boleh menjadi default universal. Keputusan ini sudah diinkorporasikan ke ADR-002 §3.4, §9, dan §10. G-02/G-21 disetujui dan diinkorporasikan melalui A09; G-06 diselesaikan melalui A10. G-01 tetap OPEN secara terpisah.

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
- `AccountProfile`: currency, trade mode, margin mode, leverage, account capability status.
- `SymbolTradingSpec`: symbol, digits, point, tick size/value, contract size, volume min/max/step, calculation/trading modes and specification status.
- `BrokerSessionSchedule`: regular weekly trade sessions and dated exceptions.
- `ClockSnapshot`: raw server timestamp, resolved UTC timestamp if known, trading-day key if resolved, session status and confidence/source version.

These are proposed contracts; exact field names/types are subject to implementation review. They do not amend `Types.mqh` until the Owner approves the design and the implementation PR is opened.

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
- For USD-quoted XAUUSD, absolute spread hard cap is **0.30 USD per troy ounce**.
- `spread_points = spread_price / SYMBOL_POINT`; `spread_cap_points = 0.30 / SYMBOL_POINT` after normalization to the policy currency. Examples: `SYMBOL_POINT=0.01` -> 30 points; `SYMBOL_POINT=0.001` -> 300 points. Point counts are derived from active symbol metadata, not hardcoded.
- `spread_atr_ratio = spread_price / ATR_M5`; maximum **0.25**, inclusive (`<=`), only when the G-01 ATR M5 definition and runtime ATR are valid.
- Both the absolute and relative caps must pass. Equality at either cap is accepted; exceeding either cap produces `SPREAD_WIDE`.
- For a gold symbol quoted in a currency other than USD, normalize to USD/oz using a valid, versioned currency-conversion profile. Missing or invalid conversion returns `UNKNOWN` and blocks new exposure.
- Validate positive `SYMBOL_POINT` and `SYMBOL_TRADE_TICK_SIZE`; invalid/missing symbol metadata returns `UNKNOWN` and blocks new exposure.

If G-01 ATR definition/runtime value is missing or invalid, the spread gate returns `UNKNOWN` and blocks new exposure; no absolute-only fallback is allowed. This policy does not change G-01's ownership of ATR timeframe/period/calculation.

### 5.4 Margin measurement — APPROVED AND INCORPORATED

B1 supplies account and symbol facts. The projected margin decision evaluates each exact candidate exposure request, including OP1 and each OP2/OP3 fill attempt.

The controlling metric is `MqlTradeCheckResult.margin_level`, the projected margin level after the candidate trade operation. The minimum is **300%**, with equality accepted: allow exposure only when the validated `margin_level >= 300.0`.

Run `OrderCheck()` against the exact candidate request. Validate its boolean result, response/retcode, and projected fields. If `OrderCheck()` returns false, the retcode/fields are invalid or inconsistent, or `margin_level` is missing/non-finite, the margin decision is `UNKNOWN` and new exposure is blocked. `OrderCheck()==true` alone does not guarantee execution; actual server response handling and G-20 retry/partial-fill mechanics remain separate.

Safe protective management of existing EA-owned positions must continue when new exposure is blocked.

## 6. Friday market schedule and daily flatten inputs — G-21

### 6.1 Separate entry block from flatten

Keep these as distinct policy events:

- `FRIDAY_ENTRY_BLOCK`: prevents new OP1 entries and pending fills every Friday at **19:00 UTC**.
- `FRIDAY_PENDING_CANCEL`: cancels GoldScalper virtual pending OP2/OP3 at the earlier of the 19:00 UTC entry-block event or the Friday flatten trigger when that flatten trigger occurs earlier.
- `FRIDAY_FLATTEN`: closes only GoldScalper-owned positions on the active managed symbol **60 minutes before the validated actual broker-symbol Friday close**.

These G-21 rules were approved by the Project Owner and incorporated into ADR-002-A09 on 2026-12-24. Cancellation is processed before a fill on the same tick. Entry/new-fill blocking starts at 19:00 UTC; if the flatten trigger occurs earlier, pending OP2/OP3 are cancelled at that earlier trigger.

### 6.2 Broker/symbol close-time source

Preferred source for the regular weekly schedule:
- Query MT5 symbol trading sessions using `SymbolInfoSessionTrade()` for the active symbol and day-of-week.
- Convert returned session times using the matched broker time policy.
- Select the relevant final Friday close only after handling symbols with multiple session intervals.

Regular weekly session metadata alone does not establish one-off holidays or early closes. Add a dated exception/override source with:
- Symbol and broker profile key.
- Trading date.
- Open/close override or CLOSED status.
- Source/provider, publication timestamp and version.
- Validation/expiry status.

Never fabricate a market-close time from a generic GMT assumption when the broker schedule is unknown.

### 6.3 Position scope

Owner-approved scope: GoldScalper-managed positions only for the active managed symbol, identified by the EA's Magic Number/ownership key and symbol. Manual trades and positions owned by another EA must not be closed by Friday flatten.

### 6.4 Pending-cancel timing

Owner-approved timing: cancel GoldScalper virtual pending OP2/OP3 at the earlier of the Friday entry-block event (19:00 UTC) or the Friday flatten trigger if that trigger occurs earlier. On a tick where cancellation and fill conditions coincide, cancellation is processed first. The existing session-union end policy remains independently applicable.

### 6.5 Flatten offset and unknown schedule behavior

The Owner approved a fixed **60-minute** offset before the validated Friday close of the actual active broker symbol. This offset is not an optimizer input.

If a valid Friday close cannot be resolved, mark the schedule `UNKNOWN`, block new entries and pending fills, keep existing SL/TP/protective management active, emit a high-severity diagnostic and require a valid schedule override. Do not invent an emergency close timestamp. Any emergency forced-flatten fallback requires a separate Owner decision.

### 6.6 DAILY_LOCK losing-OP basis

Owner-approved losing-OP rule: classify an OP as losing only when per-position net P/L is **strictly below zero** after including floating position profit, swap, and commission/fees allocated using position/deal identity and a documented accounting convention. Net P/L `>= 0` does not meet the losing-OP condition. If commission/fee allocation is incomplete or cannot be verified, classify the result as `UNKNOWN`; do not silently omit costs. G-09 remains responsible for deposits, withdrawals, credits, balance adjustments and day-start/lifetime equity baseline treatment.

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
| B1-DL-01 | Net P/L just below zero | Exact approved losing classification |
| B1-DL-02 | Net P/L equal to zero | Exact approved boundary result |
| B1-DL-03 | Cost allocation incomplete | Explicit unknown/error handling; no silent profit assumption |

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

## 10. Required Owner decisions — approval sheet

All decisions below remain OPEN until the Owner explicitly approves exact text.

| Decision | Exact question for Owner | Current recommendation (not approved) |
|---|---|---|
| G-02-A | Trading-day basis and boundary? | UTC, 00:00 UTC |
| G-02-B | What source defines broker server timezone/DST historically? | Versioned broker profile; unknown if not explicitly mapped |
| G-06-A | Which session windows are active? | London 08:00–17:00 Europe/London and New York 08:00–17:00 America/New_York |
| G-06-B | Session boundary and overlap semantics? | Start inclusive, end exclusive; overlap is one combined ACTIVE state |
| G-06-C | Spread metric and thresholds? | Both absolute <= 0.30 USD/oz (USD-quoted XAUUSD; points derived from SYMBOL_POINT) and relative <= 0.25 ATR_M5 when G-01 ATR is valid; equality accepted; invalid ATR/conversion/symbol metadata => UNKNOWN/block |
| G-06-D | Margin metric and threshold? | Projected MqlTradeCheckResult.margin_level >= 300.0%; equality accepted; invalid/unavailable OrderCheck result => UNKNOWN/block |
| G-21-A | Friday entry-block boundary? | Preserve 19:00 UTC as candidate pending explicit approval |
| G-21-B | Pending cancellation event? | Cancel at Friday entry block |
| G-21-C | Friday flatten timing? | Preserve 60 minutes before broker/symbol close as candidate pending approval |
| G-21-D | Position scope? | GoldScalper-managed positions only |
| G-21-E | Unknown/early-close schedule behavior? | Fail closed for new exposure, retain protections, require valid override; no invented close time |
| G-21-F | Losing-OP P/L basis? | Net per-position P/L including floating profit, swap, allocated commission and fees; loss is strictly < 0 |

Owner approval should be recorded separately for each decision line. Approval of a recommendation's concept does not approve any blank numeric threshold or unrelated policy.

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

**Current disposition:** B1 engineering design drafted. G-02, G-06 and G-21 are APPROVED AND INCORPORATED. G-01 remains OPEN and gates activation of ATR-relative spread policy. No broker-specific identity value is committed as a constant. No MQL5 source, parameter, CSV schema or unapproved strategy default has been changed.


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

### 13.3 G-06 — Owner-approved decision (APPROVED AND INCORPORATED via A10, 2026-12-24)

**Approved session policy:**
- London: 08:00 inclusive to 17:00 exclusive, `Europe/London`.
- New York: 08:00 inclusive to 17:00 exclusive, `America/New_York`.
- Entry eligibility is the union of the two sessions. Each timezone uses its own versioned DST rules. The union remains `ACTIVE` while either session is active; session-end pending cancellation occurs only on the transition `ACTIVE` to `OFF`.
- `SESSION_OFF` blocks new exposure and applies the approved pending-cancellation rule; it does not close or block protective management of existing positions.

**Approved relative spread policy:**
- `spread_price = Ask - Bid`; `spread_points = spread_price / SYMBOL_POINT`; `spread_atr_ratio = spread_price / ATR_M5`.
- The approved relative maximum is `spread_atr_ratio <= 0.25`, with equality accepted, only when the G-01 ATR M5 definition is approved and the runtime ATR is valid.
- Absolute cap: 0.30 USD/oz for USD-quoted XAUUSD; equality accepted. Derive points from active `SYMBOL_POINT` (point 0.01 => 30 points; point 0.001 => 300 points), never hardcode point counts. For non-USD quote currency, require a valid versioned conversion to USD/oz or return UNKNOWN/block.

**Approved margin metric and threshold:** projected `MqlTradeCheckResult.margin_level` >= 300.0%, equality accepted, after a successful and internally valid `OrderCheck()` for the exact candidate request. Missing/invalid/unavailable result returns UNKNOWN and blocks new exposure.

G-06 is APPROVED AND INCORPORATED through A10. G-01 remains independently OPEN and gates activation of the relative ATR spread test. G-20 continues to own retry/defer/skip and partial-fill policy.

### 13.4 G-21 — Owner-approved decision (APPROVED AND INCORPORATED 2026-12-24)

1. Friday entry block: **19:00 UTC**. From that time, block new OP1 entries and pending fills.
2. Cancel GoldScalper-managed virtual pending OP2/OP3 at the earlier of the 19:00 UTC entry-block event or the Friday flatten trigger if that trigger occurs earlier. Cancellation precedes fill on the same tick.
3. Flatten only positions owned by this EA on the active managed trading symbol, identified by the approved Magic Number/ownership key. Do not close manual positions or positions owned by another EA.
4. Friday flatten occurs **60 minutes before the resolved Friday close of the actual active broker symbol**. Use the validated broker/symbol weekly schedule plus dated, versioned, validated holiday/early-close overrides. `SymbolInfoSessionTrade()` supplies regular weekly session information, not a complete dated holiday calendar.
5. For missing, stale or conflicting close-time metadata: block new entries and pending fills, retain all protective position-management actions, emit a critical diagnostic, and require a valid schedule override. Do not invent an emergency close timestamp.
6. DAILY_LOCK losing-OP classification uses per-position net P/L including floating profit, swap and allocated commission/fees. Only net P/L strictly `< 0` is losing; `>= 0` does not meet the losing-OP condition. Incomplete/unverifiable cost allocation yields `UNKNOWN`; costs must not be silently omitted.
7. G-09 remains responsible for deposits, withdrawals, credits, balance adjustments and day-start/lifetime equity baseline treatment.

### 13.5 Remaining Owner inputs required for a complete G-06 decision

G-06 is complete and incorporated through A10. The independent G-01 ATR definition remains OPEN; until G-01 is approved and a valid ATR M5 value is available, the relative spread test returns UNKNOWN and blocks new exposure. No absolute-only fallback is permitted.

### 13.6 Supersession and approval boundary

A09 records G-02 and G-21 as APPROVED AND INCORPORATED; A10 completes G-06 on 2026-12-24. G-01 remains independently OPEN and blocks activation of the relative ATR spread test, but does not reopen G-06. B1 source implementation may proceed only after the documentation decision PR is accepted/merged and the implementation plan is reconciled.
