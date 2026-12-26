# Module Contract Reconciliation v1 — GoldScalper EA

**Status:** PROPOSED ENGINEERING CONTRACT — not an Owner-approved strategy amendment  
**Repository:** `yudhaforex88-cmyk/goldscalper-ea`  
**Working branch:** `docs/implementation-traceability-v1`  
**Source baseline:** PR #8 Head `1f82f6408abb4f0190ebac6545e159e4c8ec7c4d315b4a503323bdd9985fc493`  
**Matrix baseline:** Implementation Traceability Matrix v1, commit `338ec1901de01d520b14ce2b3d50b85d44c46513f0f2318ac333fb93336e6174`

> This document reconciles engineering ownership and interfaces only. It does not approve unresolved G decisions, change strategy behavior, authorize B1 source implementation, change parameters or CSV schema, or authorize PR #8 merge. Exact field names and signatures below are proposed for Owner review before implementation.

## 1. Reconciliation objectives

1. One authoritative owner for each state and decision.
2. Separate runtime facts from policy and strategy decisions.
3. Make invalid, missing, stale, conflicting and ambiguous data explicit; never silently substitute defaults.
4. Keep protective management separate from exposure-increasing authorization.
5. Avoid circular includes and duplicate calculations.
6. Make module inputs deterministic snapshots rather than independent calls to terminal/time APIs.
7. Keep B1 as a provider of account, symbol, broker-time and session facts; it does not become B5 RiskGate or B6 execution.

## 2. Baseline source findings

| File | Exact baseline blob SHA | Current contents | Reconciliation finding |
|---|---|---|---|
| `Core/Types.mqh` | `92735e6cb0961959d9856f97b8b85ff0d643592be6c63fb3ba1f9a06237f3252` | Shared enums and structs; current `AccountProfile` has name, volume min/max/step, commission/lot and margin factor | Account facts and symbol/volume facts are conflated; new B1 facts are not represented |
| `Core/Clock.mqh` | `02a7aeee2a05903b3d5b541419769cdae36c4e128d5c2d63a5ef62e840f7f4a5` | `GS_NowGMT()` returns `TimeGMT()`; `GS_IsNewBar()` reads `iTime()` | B0 helper is not a broker server-time to UTC converter and is not valid as historical tester offset evidence |
| `Account/AccountProfile.mqh` | `cbdfb6b784e8f79d500543e7dde268eb75f3be0d063cd0580d410026ccea7ccc` | Empty skeleton with TODO for currency, contract size and volume | Must implement account facts only; contract size/volume belong to symbol specification |
| `Filters/SessionFilter.mqh` | `e0aab1ff7238a8e5f02e1a56a4b3851f722d7cbc253597fab25f37b76d40f0c9` | Empty skeleton; comment suggests Friday 19:00 GMT | Must not hardcode the Friday rule or implement B1 schedule discovery; it consumes validated B1 snapshots and applies approved B5 policy |

The current `Types.mqh` `AccountProfile` is not yet a valid B1 runtime contract. No source changes are made by this reconciliation document.

## 3. Ownership model

| Concern / state | Single owner | Responsibilities | Explicitly not owned here |
|---|---|---|---|
| Raw broker/account identity | AccountProfile | Read runtime company, server, currency, trade mode, margin mode and leverage; preserve raw observed labels | Timezone inference, strategy decisions, logging credentials |
| Broker profile resolution | B1 profile resolver (new B1 component; exact file path to be settled) | Match raw identity to explicit versioned profile; report MATCHED/PARTIAL/UNKNOWN/CONFLICT | Guessing timezone or selecting a fallback broker profile |
| Broker time policy | B1 profile data + Clock | Resolve date-valid server-to-UTC policy and profile version | Using current local offset as historical evidence |
| Account capability | AccountProfile | Publish account currency, trade/margin mode, leverage and validity | Symbol tick/volume/contract facts |
| Symbol trading specification | B1 symbol-spec provider (new component; exact file path to be settled) | Publish active symbol point, digits, tick size/value, contract size, volume limits/step, calculation/trade modes and validity | Risk sizing or strategy thresholds |
| Managed-symbol ownership | B1 ownership monitor / ledger (exact module path to be settled) | Track stable position identifier/deal continuity and external transactions; publish EXCLUSIVE/MIXED/UNKNOWN | Closing/modifying positions or estimating EA-owned sub-volume |
| Clock snapshot | Clock | Capture one authoritative server timestamp per market event; normalize only with validated policy; publish UTC/day-key validity and provenance | Session eligibility policy or trade authorization |
| Broker market-session schedule | B1 schedule provider (exact module path to be settled) | Publish regular broker/symbol sessions and validated dated exceptions | London/New York strategy eligibility or Friday guard enforcement |
| London/New York session eligibility | SessionFilter (B5) | Apply approved weekday local-time union policy to valid clock/timezone data | Discovering broker profile or guessing DST |
| Spread and projected margin gates | SpreadFilter / RiskGate (B5) | Apply G-06 approved tests using valid symbol/account facts and candidate request | B1 discovery or execution |
| Order send/close/modify | OrderExecutor (B6) | Execute only validated requests; preserve separate exposure and protective paths | Broker profile resolution or strategy signal selection |
| Whole-OP P/L | Explicit OP accounting owner to be settled in B1/B6 design | Reconstruct approved A12 components from uniquely attributed lifecycle data | Guessing missing deal/fee attribution; overriding F-01 ownership guard |

## 4. Proposed shared data contracts

The following is a design proposal, not a finalized MQL5 declaration. Every structure should carry an explicit validity/status and provenance where required. Use enums rather than magic integers for status.

### 4.1 Status types

Proposed status vocabulary:

- `GS_DATA_VALID`
- `GS_DATA_UNKNOWN`
- `GS_DATA_INVALID`
- `GS_DATA_STALE`
- `GS_DATA_CONFLICT`

Profile resolution requires distinct values:

- `GS_PROFILE_MATCHED`
- `GS_PROFILE_PARTIAL`
- `GS_PROFILE_UNKNOWN`
- `GS_PROFILE_CONFLICT`

Netting ownership requires:

- `GS_OWNERSHIP_EXCLUSIVE`
- `GS_OWNERSHIP_MIXED`
- `GS_OWNERSHIP_UNKNOWN`

Do not collapse UNKNOWN and INVALID: UNKNOWN means evidence is insufficient; INVALID means evidence is present but fails validation.

### 4.2 BrokerIdentity

Proposed fields:
- Exact raw `company` and `server` labels from MT5.
- Account currency, trade mode, margin mode and leverage as observed runtime facts.
- Identity snapshot status and observation timestamp.

No account login, password, investor password or personal account identifier is part of this contract or committed fixtures.

### 4.3 BrokerProfileRef / BrokerTimePolicy

Proposed fields:
- Stable profile key and version.
- Profile resolution status.
- Identity match rule identifier.
- Time policy kind (fixed-offset or transition-table/DST).
- Validity interval and source/review metadata.
- Historical offset/transition data sufficient to resolve the event timestamp unambiguously.
- Profile provenance/version carried into the clock snapshot.

A profile key match alone is not proof that every required field is available. Missing, stale, conflicting or ambiguous time data returns UNKNOWN/CONFLICT and blocks dependent new exposure.

### 4.4 AccountProfile

Account-only facts:
- Account currency.
- Account trade mode.
- Account margin mode.
- Leverage.
- Account capability/data status.
- Observed broker identity/profile reference where valid.

Do not put symbol volume minimum/maximum/step, tick values or contract size in this structure.

### 4.5 SymbolTradingSpec

Proposed fields:
- Actual broker symbol name and logical instrument mapping key.
- Digits and point.
- Trade tick size and tick value (including required profit/loss-side distinctions if runtime properties differ).
- Contract size.
- Volume minimum, maximum and step.
- Calculation mode, trade mode and required execution/filling capabilities.
- Quote currency and price-mass-unit metadata only when supported by a validated profile/source.
- Snapshot status, source and version.

Never infer XAUUSD naming, quote currency, mass unit or contract economics from the word “gold” or a symbol suffix.

### 4.6 ClockSnapshot

Proposed fields:
- Immutable raw `TimeCurrent()` server timestamp captured once at the start of the market event.
- UTC timestamp and conversion status.
- Broker profile key/version and time-policy version used.
- UTC trading-day key and its validity.
- Snapshot sequence/event identity sufficient to prevent duplicate processing.
- Diagnostic reason when conversion/day identity is UNKNOWN.

The Clock must not call `TimeGMT()` to infer historical server offset in Strategy Tester. Swap rollover is not EA trading-day rollover.

### 4.7 BrokerSessionSchedule

Proposed fields:
- Actual symbol and profile key/version.
- Weekly regular sessions in broker-provided weekday/session form.
- Dated holiday, maintenance and early-close overrides with source/version/validity.
- Schedule status (VALID/UNKNOWN/STALE/CONFLICT).
- Validated final session close / next weekly open only when the schedule proves them.

No close time may be fabricated when schedule metadata is absent or ambiguous. Continuous symbols remain UNKNOWN for weekly-break policy unless a separate Owner policy exists.

### 4.8 OwnershipSnapshot

Proposed fields:
- Managed symbol.
- Account margin mode.
- Stable position identifier where a position exists.
- Ownership state EXCLUSIVE/MIXED/UNKNOWN.
- Evidence watermark / deal-history completeness status.
- Last validated event/deal identity and diagnostic reason.

Magic Number alone is not sufficient proof of exclusive ownership of aggregate netting volume. MIXED/UNKNOWN must prohibit aggregate close/modify/reverse and exposure/fills for that symbol, while preserving broker-side protective orders.

## 5. Proposed module interfaces and include boundaries

Signatures are conceptual. Final MQL5 signatures and exact file paths must be checked against project naming conventions and compiler constraints before implementation.

| Module | Proposed public operations | Consumes | Publishes / guarantees |
|---|---|---|---|
| AccountProfile | `GS_AccountProfileRead(...)`; `GS_AccountProfileValidate(...)` | MT5 account runtime properties | Account-only facts and explicit validity; no risk calculation |
| BrokerProfileResolver | `GS_ResolveBrokerProfile(identity,...)` | BrokerIdentity and versioned profile data | One profile result or explicit PARTIAL/UNKNOWN/CONFLICT |
| SymbolSpecProvider | `GS_ReadSymbolSpec(symbol,...)` | MT5 symbol runtime properties + validated unit/mapping metadata | SymbolTradingSpec with per-field validation |
| Clock | `GS_CaptureClockSnapshot(...)`; `GS_ResolveUtc(...)`; `GS_TradingDayKey(...)` | One server event timestamp + BrokerTimePolicy | Deterministic UTC/day key or explicit UNKNOWN |
| BrokerScheduleProvider | `GS_ReadBrokerSchedule(...)`; `GS_ResolveWeeklyBreak(...)` | Symbol session metadata + dated overrides | Valid schedule facts or explicit UNKNOWN |
| OwnershipMonitor | `GS_ValidateOwnership(...)`; `GS_OnTradeTransaction(...)` | Margin mode, stable position identifiers and deal history | EXCLUSIVE/MIXED/UNKNOWN per managed netting symbol |
| SessionFilter (B5) | `GS_EvaluateSession(...)`; `GS_EvaluateWeeklyGuard(...)` | ClockSnapshot + BrokerSessionSchedule + approved session policy | Session/weekly guard state; no broker discovery |
| RiskGate (B5) | Existing ADR contract | Valid account/symbol/clock/ownership snapshots and filter outputs | GateDecision; no direct execution |
| OrderExecutor (B6) | Existing ADR contract | Approved GateDecision/request + ownership-safe operation | OrderResult; no RiskGate dependency |

### 5.1 Dependency rules

- Every `.mqh` includes its own direct dependencies; do not rely on include order from `GoldScalper.mq5`.
- `Core/Types.mqh` must not include Account, Filters, Risk or Trade.
- `Core/Clock.mqh` may depend on shared Core contracts and a narrow profile/time-policy interface; it must not depend on SessionFilter, RiskGate or OrderExecutor.
- `Account/AccountProfile.mqh` depends on Core contracts only.
- Profile/symbol/schedule/ownership providers must not call RiskGate or OrderExecutor.
- `Filters/SessionFilter.mqh` consumes snapshots; it must not own broker-profile discovery.
- `RiskGate` may aggregate filter/account/equity/lot outputs as ADR-002 §3.1 specifies.
- `OrderExecutor` depends on Core only. It must not include or call RiskGate.
- EventLogger is called by the EA only and depends on CsvWriter; no decision module reads telemetry.

## 6. Required behavior contracts

### 6.1 Fail-closed boundary

If a required fact is UNKNOWN, INVALID, STALE or CONFLICT:
- Block only the new exposure/fill operation that depends on that fact.
- Preserve safe protective management where the ownership state and broker operation permit it.
- Do not infer from Exness, another profile, symbol name, local computer timezone or stale cached values.
- Emit diagnostic state/reason through passive telemetry without changing trading decisions.

### 6.2 F-01 ownership precedence

For netting/exchange accounts:
- EXCLUSIVE requires stable position identifier and sufficient deal-history continuity.
- Any manual/other-EA transaction affecting the managed symbol changes state to MIXED/UNKNOWN.
- MIXED/UNKNOWN blocks exposure and pending fills and prohibits aggregate close/partial-close/reverse/modify.
- Preserve existing broker-side protective orders.
- Resume only after flat and exclusive ownership is re-established.

Hedging behavior remains unchanged under the approved A12 decision.

### 6.3 F-02 accounting boundary

Whole-OP P/L formula remains exactly the A12 normative formula. This contract only defines the source-data interface and attribution boundary. The accounting owner must prove unique OP-to-position mapping and no overlap between realized and current swap; incomplete or ambiguous attribution returns UNKNOWN. F-01 MIXED/UNKNOWN ownership takes precedence and prohibits aggregate modification.

### 6.4 Time and weekly schedule boundary

- Capture TimeCurrent once per market event.
- Resolve historical UTC only through the matching validated date-aware profile.
- Trading day is UTC calendar date with inclusive 00:00:00 UTC boundary.
- Broker swap rollover is separate.
- London/New York session policy is consumed by B5 SessionFilter, not implemented as a timezone engine inside that filter.
- Weekly-break trigger and flatten timing follow approved G-21; if schedule is UNKNOWN, block dependent exposure/fills and do not invent a close time.

## 7. Module reconciliation actions

| Priority | Action | Files affected | Change type | Hold point |
|---:|---|---|---|---|
| 1 | Confirm the proposed shared status and snapshot contracts; remove semantic ambiguity in the current AccountProfile struct | `Core/Types.mqh` | Source contract change | Owner/engineering contract approval; no source change in this document |
| 2 | Split account-only facts from symbol trading specification | `Core/Types.mqh`, `Account/AccountProfile.mqh`, new B1 symbol provider | B1 source | PR #8 acceptance/merge and B1 plan gate |
| 3 | Replace misleading `GS_NowGMT()` use with immutable server-time snapshot and explicit conversion interface | `Core/Clock.mqh`, profile/time provider | B1 source | PR #8 acceptance/merge; historical policy fixtures required |
| 4 | Define versioned broker profile data format and validation | New B1 profile data/resolver files | B1 source/config | Owner acceptance of engineering design and data custody approach |
| 5 | Define symbol mapping and spec validity contract | New B1 symbol provider/profile data | B1 source/config | Two-profile acceptance fixtures |
| 6 | Define broker session schedule and dated exception provider | New B1 schedule provider/profile data | B1 source/config | Source provenance/validity and test fixtures |
| 7 | Define netting ownership monitor and continuity ledger | New B1 ownership component | B1 source | A12 already incorporated; B1 plan and restart/recovery contract still required |
| 8 | Make SessionFilter consume snapshots and apply only approved B5 policy | `Filters/SessionFilter.mqh` | B5 source | Keep out of B1 implementation; preserve B1/B5 boundary |
| 9 | Define whole-OP accounting data adapter and ownership | New B1/B6 component(s) | Design then B6 source | Explicit owner and test fixtures; no duplicate counting |
| 10 | Align source include comments and dependency manifest with ADR-002 §3.1 | Affected `.mqh` files and manifest | Mechanical/source-contract change | Perform as a separately scoped, tested reconciliation |

## 8. Acceptance tests required before implementation can be called complete

| Test ID | Contract | Minimum deterministic cases |
|---|---|---|
| MC-01 | Status semantics | VALID, UNKNOWN, INVALID, STALE and CONFLICT remain distinguishable |
| MC-02 | Account/symbol separation | Account profile contains no symbol volume/tick/contract fields; symbol spec contains no account margin-mode ownership |
| MC-03 | Profile resolution | exact match, no match, partial match, multiple match and conflicting metadata |
| MC-04 | Clock conversion | fixed offset, DST transition, repeated/skipped local time, expired profile, ambiguous policy |
| MC-05 | Trading-day key | immediately before, exactly at and immediately after 00:00:00 UTC; swap rollover does not reset day |
| MC-06 | Snapshot immutability | one TimeCurrent read per event; every consumer sees same timestamp/profile version |
| MC-07 | Symbol mapping/spec | alias/suffix mapping; invalid point/tick/volume fields; differing digits/contract/volume step |
| MC-08 | Session schedule | regular sessions, holiday, early close, missing/stale/conflicting override |
| MC-09 | Session union | London and New York independent DST; Monday–Friday; start inclusive/end exclusive; ACTIVE→OFF only when union turns OFF |
| MC-10 | Weekly interruption | earlier of Friday 19:00 UTC and validated final close−60m; pending cancel precedes same-tick fill; UNKNOWN schedule does not fabricate close |
| MC-11 | Ownership continuity | hedging unchanged; netting exclusive; external/manual/other-EA deal changes state to MIXED/UNKNOWN; restart/history gap UNKNOWN |
| MC-12 | Ownership safety | MIXED/UNKNOWN prohibits aggregate close/modify/reverse and new exposure/fills; broker-side protection preserved |
| MC-13 | Whole-OP source data | unique OP-to-position mapping; realized partial exits, remaining floating, swap and charged costs attributed once |
| MC-14 | Cross-broker determinism | at least two validated profiles; normalized event replay yields identical outputs for identical inputs |

These are engineering contract tests. They do not substitute for the B1 evidence checklist or MetaEditor/MT5 runtime validation.

## 9. Open engineering questions (not strategy decisions)

1. Define the concrete hybrid profile packaging, local override precedence, update/version/expiry behavior, and integrity mechanism without committing credentials or personal account data. The high-level Hybrid + Controlled Online Synchronization + Offline Runtime Cache architecture is Owner-approved.
2. Define the timezone transition dataset format, coverage, update cadence, provenance, expiry and deterministic Strategy Tester pinning. The Project Owner has approved Python as the build/release-time dataset generator; no network dependency may be assumed during runtime.
3. What is the exact restart persistence format for ownership continuity and last committed trading-day key? Define corruption, stale version and partial-write recovery.
4. Which MQL5 runtime properties are available and reliable for each required symbol/account field? Any unavailable field must be explicitly UNKNOWN rather than synthesized.
5. How are OP identifiers mapped to stable position identifiers across partial fills, partial closes and broker-specific deal histories?
6. Who owns the accounting adapter/ledger boundary between B1 data capture and B6 basket lifecycle? Avoid placing order management in B1.
7. What is the source and lifecycle for dated holidays/early closes and weekly schedule exceptions? A broker's regular weekly schedule alone does not prove a holiday override.
8. Which existing dependency-manifest format is canonical, and how are the proposed direct include boundaries enforced by lint?

These questions are engineering design issues. They do not authorize changing G-01…G-30.

## 10. Disposition and next gate

**Module Contract Reconciliation v1 — PROPOSED ENGINEERING CONTRACT.**

Completed:
- Inspected exact source baseline blobs for Types, Clock, AccountProfile and SessionFilter.
- Identified account/symbol data conflation and the incomplete B0 clock helper.
- Assigned proposed single ownership boundaries.
- Defined proposed shared snapshots, interfaces, dependency constraints and acceptance tests.

Not completed / not authorized:
- No MQL5 source files changed.
- No strategy decision or parameter changed.
- No CSV schema changed.
- High-level hybrid Broker Profile storage and controlled synchronization architecture approved; concrete profile schema, dataset source and runtime update mechanics remain to be specified.
- No B1 source implementation started.
- PR #8 remains OPEN / NOT MERGED; this document does not accept or merge it.

**Next action:** Owner reviews the proposed engineering contracts and resolves the engineering questions needed for a B1 implementation plan. After the PR #8 gate is satisfied, implement B1 in its own source branch and PR with two-profile test fixtures and exact-SHA evidence.

## 11. Owner decision — Broker Profile storage architecture

**Decision:** OPTION C — HYBRID.  
**Decision authority:** Project Owner.  
**Recorded:** 2026-12-26.  
**Scope:** B1 engineering architecture only; this is not a strategy or parameter amendment.

The approved direction is:

1. Bundle the primary validated broker profiles and required historical fixtures with the EA distribution so baseline operation and Strategy Tester replay do not depend on network access or mutable external data.
2. Permit local profile overrides for development and controlled deployment only when they pass the same schema, integrity, version, provenance, validity/expiry and semantic validation as bundled profiles.
3. Resolve a profile deterministically from observed broker identity and explicit match rules. Never infer a timezone, symbol economics, trading schedule or broker behavior from a broker name, symbol suffix or an assumed default.
4. Preserve the profile key, profile version, data version and provenance in the relevant runtime snapshots and diagnostics so test results can be reproduced.
5. Treat missing, stale, invalid, ambiguous or conflicting profile data as UNKNOWN/INVALID/STALE/CONFLICT as appropriate; block dependent new exposure and pending fills. No silent fallback to another profile.
6. Do not store credentials, account login identifiers or other personal account data in profile files, fixtures, source control or diagnostics.

**Non-goals / boundaries:**
- Exness remains a sample development environment, not a preferred or exclusive broker.
- This decision does not approve any specific broker profile, timezone/DST dataset, symbol mapping, session schedule, or holiday calendar.
- This decision does not change trading strategy, locked parameters, GS-PARAM-HASH-V2, CSV schema, F-01/F-02 or other Owner-approved decisions.
- This decision does not authorize B1 source implementation before the PR #8 acceptance/merge gate and the B1 implementation-plan gate are satisfied.

**Follow-up:** Define the offline timezone-transition representation, provenance, coverage and deterministic resolution rules for live operation and Strategy Tester. Then specify local override precedence, integrity mechanism, expiry handling and recovery behavior in the B1 implementation plan.


## 12. Owner decision — Controlled online synchronization with offline runtime

**Decision:** APPROVED — HYBRID BROKER PROFILE + CONTROLLED ONLINE SYNCHRONIZATION + OFFLINE RUNTIME CACHE.  
**Decision authority:** Project Owner.  
**Recorded:** 2026-12-26.  
**Scope:** B1 engineering architecture only; this is not a strategy or parameter amendment.

The approved operating model is:

1. **Online update channel:** the EA distribution/runtime may obtain new Broker Profile and timezone/DST dataset versions from a designated controlled repository or update source. The exact source, transport and authentication/integrity mechanism remain implementation-plan items.
2. **Validate before activation:** an update must pass schema compatibility, integrity, version, provenance, validity/expiry and semantic checks before it can become active.
3. **Offline runtime:** runtime decisions use the last successfully validated local dataset. Live operation and Strategy Tester must not require network access to resolve broker time or historical UTC.
4. **Cache continuity:** a failed or unavailable online update does not invalidate a still-valid local profile. The active validated version remains in use until its validity policy says otherwise.
5. **Fail-closed expiry:** when the required profile or transition data is missing, expired, stale, ambiguous, conflicting or invalid for the event date, dependent new exposure and pending fills are blocked. No guessed offset or silent fallback is permitted.
6. **Atomic activation and rollback:** updates must not be read while partially written. Activation is atomic; retain a previously validated version for rollback. A failed candidate update must never corrupt or replace the active validated version.
7. **Reproducibility:** each clock/profile snapshot and relevant diagnostic must identify the profile key, profile version, dataset version and provenance used. Strategy Tester runs must pin the exact dataset version so identical inputs produce deterministic results.
8. **Strategy isolation:** online synchronization may update only validated broker/profile reference data. It must not change strategy logic, locked parameters, optimizer settings, GS-PARAM-HASH-V2, CSV schema, or Owner-approved trading decisions.
9. **Security and privacy:** no account credentials, account login identifiers or other personal account data may be stored in the profile dataset or update package.

**Failure behavior:**

| Condition | Required behavior |
|---|---|
| Online source unavailable; local cache valid | Continue using validated local cache |
| Candidate update fails validation | Reject candidate; retain active validated version |
| Local cache missing or corrupted | Mark required profile/time data UNKNOWN or INVALID; block dependent new exposure |
| Required dataset expired for event date | Block dependent new exposure and pending fills |
| Version/schema conflict | Reject ambiguous candidate; emit diagnostic |
| Strategy Tester dataset version not pinned | Test is not reproducible; do not claim deterministic validation |

**Not yet decided:** designated online source/operator, transport, signature or checksum scheme, update cadence, exact local storage path, profile schema, transition dataset format and geographic/timezone coverage, expiry policy values, and offline recovery procedure. These require explicit engineering specification; they are not implied by this Owner decision.

**Implementation boundary:** This approval records the high-level architecture only. It does not authorize B1 source implementation before the PR #8 acceptance/merge gate and B1 implementation-plan gate are satisfied.


## 13. Owner decision — IANA timezone/DST source and generated transition dataset

**Decision:** APPROVED — IANA Time Zone Database (tzdb) as the primary source of timezone and DST rules, with a generated, versioned transition dataset bundled for offline runtime.  
**Decision authority:** Project Owner.  
**Recorded:** 2026-12-26.  
**Scope:** B1 engineering architecture only; this is not a strategy or parameter amendment.

The approved direction is:

1. Use IANA tzdb as the authoritative upstream source for timezone identifiers and historical/future timezone transition rules.
2. Generate a compact transition table suitable for MQL5 runtime consumption. The EA runtime must not need to parse the full upstream tzdb source.
3. Bundle the generated, versioned transition dataset with the EA distribution so time conversion works offline and remains deterministic in Strategy Tester.
4. Keep the upstream tzdb release identifier, generator version, generation timestamp, coverage interval, timezone identifiers, source provenance and dataset version as auditable metadata.
5. Represent transitions explicitly with UTC transition instant, offset before and offset after. Conversion must use the event date and the matched Broker Profile's explicit timezone/offset policy.
6. Pin the exact generated dataset version in Strategy Tester fixtures and test metadata. Updating tzdb must not silently alter the result of a historical test; a new dataset version requires an explicit test baseline/version change.
7. Reject unsupported timezone identifiers, insufficient coverage, invalid transition sequences and ambiguous/conflicting Broker Profile mappings. Do not infer timezone from broker name or symbol name.
8. Continue to apply the approved controlled online synchronization and offline runtime cache policy: updates are validated before activation, activated atomically, and a failed update does not replace a valid active dataset.

**Conversion boundary:** A broker server timestamp is not necessarily a UTC timestamp. The matched Broker Profile must explicitly identify the applicable timezone or fixed-offset policy. Local wall-clock timestamps that fall into a repeated or skipped interval must not be guessed; if the available MT5 event evidence and profile policy cannot uniquely resolve the instant, return UNKNOWN and block dependent new exposure/fills.

**Not yet decided:** exact tzdb release baseline, Python generator implementation and dependencies, generated file encoding and schema, supported timezone coverage, historical coverage start/end, update cadence, integrity/signature mechanism, and validation fixtures. These are implementation-plan details and must be specified before source implementation.

**Non-goals / boundaries:**
- This decision does not approve any specific broker's timezone or DST rules.
- This decision does not establish that all broker server clocks follow an IANA zone; fixed-offset profiles remain possible where explicitly validated.
- This decision does not authorize online network calls during trading-time conversion.
- This decision does not change strategy, parameters, GS-PARAM-HASH-V2, CSV schema, F-01/F-02 or other approved Owner decisions.
- This decision does not authorize B1 source implementation before the PR #8 acceptance/merge gate and B1 implementation-plan gate are satisfied.


## 14. Owner decision — Python timezone dataset generator

**Decision:** APPROVED — Python generator executed during the controlled build/release process; generated transition data is consumed by the EA as a bundled runtime artifact.  
**Decision authority:** Project Owner.  
**Recorded:** 2026-12-26.  
**Scope:** B1 engineering architecture and build tooling only; this is not a strategy or parameter amendment.

The approved direction is:

1. Implement the IANA tzdb-to-transition-table generator in Python as a build/release-time tool. The generator is not part of the EA runtime and must not execute inside MetaTrader during trading-time conversion.
2. The generator consumes a pinned IANA tzdb release/source artifact and explicit generation configuration. It must not silently download a moving/latest source during a reproducible build.
3. The generator emits a compact, deterministic, versioned transition dataset suitable for MQL5 consumption. Identical pinned inputs and generator versions must produce byte-identical output.
4. Generated metadata must identify the upstream tzdb release, generator version, generation configuration, covered timezone identifiers, UTC coverage interval, dataset schema/version, source provenance and integrity digest.
5. Build/release validation must reject unsupported zones, missing coverage, malformed transitions, non-monotonic transition instants, inconsistent before/after offsets, duplicate/conflicting entries and output outside the declared coverage.
6. The generated dataset must be tested independently of the EA runtime and then consumed through the approved offline runtime/cache mechanism. Strategy Tester fixtures must pin the exact dataset artifact/version.
7. Python and generator dependencies must be pinned for reproducibility. The generator must run in a controlled build/release environment; it must not require network access once the pinned source artifact and dependencies are available.
8. The generator must not edit strategy source, locked parameters, optimizer settings, GS-PARAM-HASH-V2 definitions, CSV schema, or Owner decisions.

**Not yet decided:** exact Python version, dependency/package selection, tzdb release baseline, output encoding/schema, supported timezone list and coverage window, build command/integration, artifact signing or checksum policy, and the detailed golden/property test corpus. These remain implementation-plan decisions.

**Implementation boundary:** This approval authorizes specification and build-tool planning only. It does not authorize B1 source implementation before the PR #8 acceptance/merge gate and B1 implementation-plan gate are satisfied.


## 15. Dataset Generator Specification v1

A dedicated **PROPOSED ENGINEERING SPECIFICATION v1** has been created:

- `goldscalper-ea/docs/coding/timezone-dataset-generator-spec-v1.md`
- [Timezone Dataset Generator Specification v1](https://github.com/yudhaforex88-cmyk/goldscalper-ea/blob/docs/implementation-traceability-v1/goldscalper-ea/docs/coding/timezone-dataset-generator-spec-v1.md)

The specification defines the generator's input contract, logical transition record model, manifest metadata, UTC coverage semantics, deterministic output requirements, validation rules, Python build constraints, local-time ambiguity semantics, golden/property tests, build integration, acceptance criteria, and unresolved Owner decisions.

The specification does not freeze the physical output encoding, exact Python version/dependencies, tzdb release, timezone/coverage list, digest/signature policy, or CI integration. Those remain OPEN and must be resolved before implementation. It does not authorize MQL5 source implementation or bypass the PR #8 acceptance/merge and B1 implementation-plan gates.
