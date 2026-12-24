# B1 Account & Clock Engine — Technical Specification Proposal

**Document ID:** GS-B1-SPEC-2026-12-24  
**Status:** DRAFT / PROPOSED — OWNER DECISIONS REQUIRED  
**Baseline repository:** `yudhaforex88-cmyk/goldscalper-ea`  
**Baseline branch:** `docs/g22-document-control`  
**Baseline HEAD:** `3d7bf1c193992c21afb48b4eb1d128478646c29a2dfaacd7894ce3d0964f90ac`  
**Working branch:** `docs/b1-account-clock-design`  
**Normative authority:** `docs/adr-002-alur-logika.md` and the Owner decision register  
**Purpose:** define the B1 engineering design and make G-02, G-06 and G-21 decision requirements explicit before implementation.

> This document is a design proposal. It does not approve or incorporate G-02, G-06 or G-21, change strategy behavior, authorize B1 source implementation, set broker-specific constants, or change CSV schema. An OPEN decision remains OPEN until the Project Owner approves exact wording and the approved wording is incorporated into ADR-002.

> **Approved architecture overlay — ARCH-01/A08 (2026-12-24):** GoldScalper EA ditujukan untuk broker MT5 yang didukung melalui profil/adaptor tervalidasi. Exness hanya sampel pengembangan/pengujian; Exness UTC+0, rollover, holiday schedule, nama server, dan karakteristik XAUUSD tidak boleh menjadi default universal. Keputusan ini sudah diinkorporasikan ke ADR-002 §3.4, §9, dan §10. G-02, G-06, dan G-21 tetap OPEN; bagian B1 lain dalam dokumen ini tetap proposal sampai disetujui terpisah.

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

### 4.3 Trading-day identity — G-02

The code must not equate broker server midnight, UTC midnight, swap rollover, and EA trading-day rollover. They are separate concepts.

Candidate policy A (recommended for Owner consideration):
- Trading-day calendar basis: UTC.
- Boundary: 00:00 UTC.
- Trading-day key: UTC date after applying the approved boundary convention.

Candidate policy B:
- Trading-day calendar basis: broker-local server time.
- Boundary: explicit broker-local time.
- Historical server DST policy must be available and versioned.

The Owner must choose the calendar basis and exact boundary. Until then, `GS_GetTradingDayKey()` must return unresolved/disabled for production behavior; no implicit 00:00 boundary may be inserted.

Rollover event contract after approval:
1. Compute the current trading-day key from the immutable clock snapshot.
2. Compare it with the last committed key.
3. Emit exactly one `DAY_ROLLOVER` event for each newly observed key.
4. If multiple days were missed while the terminal was offline, record the gap; do not fabricate intermediate equity snapshots or repeated daily resets.
5. Resume from persisted state only when its schema/version and source identity are valid; otherwise surface a recovery-required state.
6. Equity baseline and cash-flow treatment remain governed by G-09; G-02 does not decide deposits, withdrawals, credits or balance adjustments.

## 5. Session schedule and spread/margin inputs — G-06

### 5.1 London and New York sessions

Candidate schedule for Owner consideration (not an approved default):

| Session | Timezone identifier | Candidate local interval |
|---|---|---|
| London | `Europe/London` | 08:00 inclusive to 17:00 exclusive |
| New York | `America/New_York` | 08:00 inclusive to 17:00 exclusive |

The Owner must approve:
- Whether these are the intended sessions and exact intervals.
- Whether entry is allowed during either session (union) or only during a specifically selected window.
- Whether session start is inclusive and end exclusive.
- How overlap is represented for telemetry and whether it is one combined ACTIVE state.
- Whether pending virtual OPs are cancelled at the end of either session, as the current ADR-002 summary states, or only at the end of the combined eligible window.

DST must be evaluated independently for London and New York using date-aware, versioned timezone transition rules. A fixed GMT offset is not acceptable across the full year.

B1 publishes `ACTIVE`, `OFF`, or `UNKNOWN` session state. B5 `SessionFilter` applies entry/pending policy. Session OFF must not itself close or block protective management of existing positions.

### 5.2 Timezone-rule implementation

MQL5 runtime account APIs do not provide a complete IANA timezone database. The implementation must therefore use an explicit, versioned timezone-rule source suitable for both live terminal and Strategy Tester.

Acceptable design options for later implementation review:
1. A generated MQL5 transition table checked into source, with source URL/version/date and reproducible generator.
2. A versioned data file distributed with the EA, with strict schema validation, checksum and tester-file handling.

Do not rely on the Windows machine's current timezone configuration to reproduce historical London/New York DST transitions. Tests must use fixed expected UTC transition instants and must not depend on the operator computer's locale.

### 5.3 Spread measurement

The discovery layer supplies Bid, Ask, `SYMBOL_POINT`, symbol digits and the approved ATR snapshot when available.

Candidate measurements:
- `spread_price = Ask - Bid`
- `spread_points = (Ask - Bid) / SYMBOL_POINT`
- `spread_atr_ratio = spread_price / ATR_M5`

The Owner must decide:
- Whether both a relative ATR cap and an absolute points cap are required.
- The numeric threshold for each cap.
- Whether the rejection boundary is `>` or `>=`.
- Whether a missing/invalid ATR blocks spread evaluation or falls back to an approved absolute-only mode.

The current `SpreadFilter.mqh` comment mentioning 25% of M5 ATR is not an approval. G-01 ATR policy is also required before the relative measure can be activated. B1 only publishes the inputs; B5 implements `SPREAD_WIDE`.

### 5.4 Margin measurement

B1 supplies account and symbol facts. The actual projected margin decision belongs to B5/B6 and must evaluate the candidate trade, not only the current free-margin snapshot.

Candidate implementation approach:
- Build the exact candidate request using the intended symbol, direction and volume.
- Run `OrderCheck()` for the candidate request.
- Inspect the returned projected margin/free-margin/margin-level fields available in `MqlTradeCheckResult`.
- Compare against an Owner-approved minimum and record the exact unit and boundary.
- Re-evaluate on each OP/pending-fill attempt, because account exposure may have changed.

Owner decision required:
- Select the controlling metric (projected margin level, projected free margin, or both).
- Define its unit and minimum threshold.
- Define the `>=` / `>` boundary.
- Define behavior when OrderCheck is unavailable or returns an invalid result.

G-20 separately governs retry/defer/skip behavior and partial fills. G-06 must not silently decide those mechanics.

## 6. Friday market schedule and daily flatten inputs — G-21

### 6.1 Separate entry block from flatten

Keep these as distinct policy events:

- `FRIDAY_ENTRY_BLOCK`: prevents new OP1 entries and pending fills at the Owner-approved boundary.
- `FRIDAY_PENDING_CANCEL`: cancels EA-managed virtual pending OPs at the Owner-approved event.
- `FRIDAY_FLATTEN`: sends close instructions for the Owner-approved position scope at the approved offset before the relevant broker/symbol close.

The current ADR-002 text records 19:00 GMT as the Friday entry-block candidate and 60 minutes before broker market close as the flatten candidate. G-21 remains OPEN; these values must not be represented as finally approved until the Owner confirms them.

A04 proposes separating entry block and flatten. This design supports that separation without treating A04 as an approved strategy amendment.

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

Owner must explicitly decide whether Friday flatten applies to:
- GoldScalper-managed positions only (recommended: filter by the EA's magic number and intended symbol/ownership key); or
- All positions in the account.

The implementation must not accidentally close manual trades or positions owned by another EA. If the Owner intends account-wide closure, it must be an explicit, separately tested authorization.

### 6.4 Pending-cancel timing

Options:
- A (recommended): cancel GoldScalper pending OP2/OP3 at the Friday entry-block event, so they cannot fill during the pre-close interval.
- B: cancel at the flatten event only.

The Owner must choose. The same policy must define the interaction with session-end cancellation and any already-triggered fill on the same tick. Existing ADR ordering still requires cancellation before fill.

### 6.5 Flatten offset and unknown schedule behavior

The Owner must decide whether the current 60-minute offset remains fixed or becomes a configurable policy value. It must not become an optimizer input.

Recommended fail-safe when a valid Friday close cannot be resolved:
- Mark the market-close schedule UNKNOWN.
- Block new entries and pending fills.
- Keep existing SL/TP/protective management active.
- Emit a high-severity diagnostic and require an explicit operator-approved schedule override.
- Do not invent an emergency close timestamp.

If the Owner wants a forced emergency flatten when schedule metadata is unavailable, its exact fallback source/time must be specified and tested separately.

### 6.6 DAILY_LOCK losing-OP basis

ADR-002 says DAILY_LOCK closes losing OPs and allows profitable OPs to continue, but G-21/A04 identifies the need to define what “losing” means.

Candidate per-position net P/L:
- Current floating position profit.
- Swap accrued for that position.
- Commission and fees allocated to that position using deal/position identity and a documented accounting convention.

Candidate boundary:
- Net P/L < 0: losing OP.
- Net P/L >= 0: do not close under this losing-OP rule.

Owner must approve the P/L components, allocation method, exact boundary, and behavior when cost allocation is incomplete. Deposit/withdrawal/credit/balance adjustment treatment for day-start equity remains G-09 and is not decided here.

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
| B1-RM-04 | OrderCheck projected margin fields | Correct raw values surfaced; threshold applied only after Owner approval |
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
| G-06-C | Spread metric and thresholds? | Relative ATR cap plus absolute points cap; numeric values remain blank until Owner provides them |
| G-06-D | Margin metric and threshold? | Projected margin level/free margin from OrderCheck; metric, unit and numeric minimum need Owner decision |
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

**Current disposition:** B1 engineering design drafted. G-02, G-06 and G-21 remain OPEN. No broker-specific identity value is committed as a constant. No MQL5 source, strategy default, parameter, CSV schema or normative ADR text has been changed.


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

### 13.2 G-02 — refined Owner decision wording

**Proposed exact resolution (not approved yet):**

1. For the Exness profile, the MT5 trade-server timestamp is interpreted as UTC+0, based on the documented Exness server timezone policy.
2. The EA trading day changes at **00:00:00 UTC**. The date key is the UTC calendar date; the boundary is inclusive for the new day.
3. The EA trading-day rollover is distinct from Exness swap rollover (21:00 UTC in summer / 22:00 UTC in winter). Swap rollover must not reset daily counters, release DAILY_LOCK, or change the EA trading-day key.
4. `TimeCurrent()` is captured once per tick as the authoritative market-event timestamp. Under the Exness UTC+0 profile, that timestamp is already UTC. For brokers without an explicitly validated time profile, UTC conversion and trading-day identity are UNKNOWN; do not guess.
5. In Strategy Tester, the same historical server-time series and the same versioned profile policy must produce the same UTC/day-key results. `TimeGMT()` must not be used to derive historical server offset in the tester.

MQL5 references:
- `TimeCurrent()` returns the last known trade-server quote time and is simulated from historical data in Strategy Tester: https://www.mql5.com/en/docs/dateandtime/timecurrent
- In Strategy Tester, `TimeGMT()` equals simulated server time, so it cannot independently recover the historical server offset: https://www.mql5.com/en/docs/dateandtime/timegmt and https://www.mql5.com/en/docs/runtime/testing

**Status:** proposed decision; G-02 remains OPEN until Owner approval and ADR-002 incorporation.

### 13.3 G-06 — refined Owner decision wording

**Session-window proposal (not approved yet):**
- London: 08:00 inclusive to 17:00 exclusive, `Europe/London`.
- New York: 08:00 inclusive to 17:00 exclusive, `America/New_York`.
- The eligible strategy window is the union of the two sessions.
- London and New York DST rules are resolved independently by a versioned timezone-rule dataset.
- The combined session state remains ACTIVE while either session is active. Session-end cancellation occurs only when the union changes from ACTIVE to OFF.
- `SESSION_OFF` blocks new exposure and applies the approved pending-cancellation policy; it does not close or block protective management of existing positions.

These intervals are strategy-session choices, not claims about the broker's XAUUSD execution hours. They require explicit Owner approval.

**Spread proposal:**
- Calculate `spread_price = Ask - Bid`.
- Calculate `spread_points = spread_price / SYMBOL_POINT`.
- Calculate `spread_atr_ratio = spread_price / ATR_M5` only when the approved G-01 ATR value is valid.
- Candidate relative threshold: `spread_atr_ratio <= 0.25`, reflected by the existing SpreadFilter comment but not previously approved.
- Add an absolute hard cap in symbol points. Its numeric value and exact `>` / `>=` boundary remain unset pending Owner input and recorded Exness XAUUSD quote/spread observations. Do not invent this value from digits or one sample quote.
- Until both limits and boundary are approved, G-06 spread policy remains OPEN.

**Margin proposal:**
- Use `OrderCheck()` with the exact candidate order request before each exposure-increasing action.
- Capture `MqlTradeCheckResult.retcode`, `margin`, `margin_free`, and `margin_level`.
- The Owner must select the controlling threshold (projected margin level, projected free margin, or both), numeric minimum, unit, and comparison boundary.
- `OrderCheck()==true` alone is not proof that execution will succeed; actual server response handling remains in B6 and retry/partial-fill policy remains G-20.
- Until the numeric/metric policy is approved, G-06 margin policy remains OPEN.

MQL5 references:
- `OrderCheck()`: https://www.mql5.com/en/docs/trading/ordercheck
- `MqlTradeCheckResult` fields: https://www.mql5.com/en/docs/constants/structures/mqltradecheckresult

**Status:** the session concept and measurement contract are proposed; G-06 remains OPEN because session hours and numeric spread/margin policy have not all been approved.

### 13.4 G-21 — refined Owner decision wording

**Proposed exact resolution (not approved yet):**

1. Keep the existing ADR-002 Friday entry-block candidate at **19:00 UTC Friday**.
2. At the same event, cancel all GoldScalper-managed virtual pending OP2/OP3 and prevent new OP1 entries and pending fills.
3. Flatten only positions owned by this EA for the configured trading symbol, identified by the approved Magic Number/ownership key. Do not close manual positions or positions owned by another EA.
4. Trigger Friday flatten at **60 minutes before the resolved Friday close of the actual broker symbol** (the selected XAUUSD trading symbol), not 60 minutes before a generic forex-market close.
5. Use `SymbolInfoSessionTrade()` for the regular weekly session schedule. It returns session start/end times for a weekday, not a complete dated holiday calendar. Dated Exness holiday/early-close overrides must be separately versioned and validated against the broker's current instrument-trading-hours schedule.
6. For a missing, stale, or conflicting close-time schedule: block new entries and pending fills; retain all protective position-management actions; emit a critical diagnostic; require a valid schedule override. Do not invent an emergency close timestamp. An emergency forced-close fallback would require a separate explicit Owner decision.
7. When DAILY_LOCK invokes the existing losing-OP close rule, classify an OP as losing only when its per-position net P/L is strictly below zero after including floating profit, swap, allocated commission, and fees. Cost allocation must be based on the position/deal identity and must not silently omit unavailable cost data. Net P/L equal to or greater than zero does not meet this losing-OP condition.
8. G-09 remains responsible for deposits, withdrawals, credits, balance adjustments, and day-start/lifetime equity baseline treatment; G-21 does not resolve those cash-flow rules.

Exness schedule references:
- Instrument trading hours, including holiday and maintenance schedule context: https://get.exness.help/hc/en-us/articles/4405235684498-Instrument-trading-hours
- Holiday trading hours, which are date-specific, shown in UTC+0 and subject to change: https://get.exness.help/hc/en-us/articles/17923046759836-Holiday-trading-hours
- MQL5 weekly symbol-session API: https://www.mql5.com/en/docs/marketinformation/symbolinfosessiontrade

**Status:** proposed decision; G-21 remains OPEN until Owner approval and ADR-002 incorporation.

### 13.5 Remaining Owner inputs required for a complete G-06 decision

Two numerical policy inputs cannot be established from the current code or broker documentation without turning an arbitrary value into a strategy decision:

1. **XAUUSD absolute spread hard cap:** provide the maximum allowed spread in actual XAUUSD `SYMBOL_POINT` units (and confirm whether equality is accepted). The relative 0.25 ATR candidate is a separate limit and does not replace the absolute cap.
2. **Minimum projected margin threshold:** choose the controlling metric and value, for example projected margin level in percent, projected free margin in account currency, or both. Also define the equality boundary.

These values should be selected from the strategy's risk policy and a representative Exness quote/contract sample, not inferred from the broker name or server.

### 13.6 Supersession and approval boundary

This section refines the recommendations in §10 but does not mark any decision APPROVED. G-02, G-06 and G-21 stay OPEN in the canonical register. No Owner approval date is implied by this technical refinement. After the Owner approves exact wording and supplies the two G-06 numeric inputs, update the decision register and incorporate the approved text into ADR-002 before B1 implementation.
