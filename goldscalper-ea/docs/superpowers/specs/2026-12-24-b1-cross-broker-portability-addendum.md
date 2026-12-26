# B1 Cross-Broker Portability Addendum

**Document ID:** GS-B1-ADD-2026-12-24-CB  
**Status:** OWNER-APPROVED / INCORPORATED — 2026-12-24 (ARCH-01 / ADR-002-A08)  
**Applies to:** `2026-12-24-b1-account-clock-specification.md`  
**Purpose:** establish broker portability as a system-level requirement and clarify the limited role of Exness in development.

## 1. Owner clarification

**Exness is only a sample broker/environment for development, smoke testing, and evidence collection. It is not the target-broker restriction, the universal broker model, or a normative strategy assumption.**

GoldScalper EA is intended to be broker-agnostic and usable across MT5 brokers, subject to a validated runtime/configuration profile for each broker-account-server-symbol combination. No strategy rule or core architecture may assume that every broker behaves like Exness.

The Exness company/server labels (including `Exness-MT5Trial17`), UTC+0 server-time policy, rollover examples, holiday schedule, and XAUUSD trading-hours observations are sample-profile data only. They must not become hardcoded universal constants, required identity matches, or eligibility conditions for the EA.

## 2. Governing architecture requirements

1. **Runtime discovery first.** Read the connected account, company, server, account mode, currency, leverage, margin mode, and active symbol properties from MT5. Preserve the raw observed values for diagnostics; do not use broker-name or server-name text as proof of timezone, DST, contract, or trading rules.
2. **Broker profiles are data/configuration, not strategy branches.** Resolve a broker profile through explicit, versioned metadata/configuration. It must be possible to add or update a supported broker profile without changing strategy logic. A profile may match company, server, account type, and applicable symbol mapping, but identity matching must remain separate from time-policy validation.
3. **Time normalization is per profile and historical date.** Convert the broker's server timestamp to UTC only with an explicit, validated server-time policy covering the event date, including DST/offset transitions where applicable. Exness UTC+0 is one sample profile, not a global default. Never infer an offset from a server label or use the workstation's current timezone as a substitute.
4. **Strategy time policy is broker-neutral.** The Owner-approved UTC trading-day boundary (G-02), London/New York session windows and Friday/weekly-break rules (G-06/G-21) are stated in their approved time bases, not in Exness server time. Each broker adapter converts its server timestamps into that basis using explicit, validated historical profiles. A09/A10/A11 contain the Owner approval and later refinements.
5. **Symbol properties are discovered, not assumed.** Resolve the configured logical instrument (for example, the strategy's gold instrument) to the actual broker symbol name. Support broker suffixes/prefixes and broker-specific symbol names through explicit mapping/configuration. Read point, digits, tick size/value, contract size, volume min/max/step, calculation/trade mode, and session schedule at runtime. Do not assume every broker's gold symbol is literally `XAUUSD` or has the same point/contract/volume specification.
6. **Sessions and market-close data are broker/symbol-specific.** Query regular trading sessions for the actual selected symbol. Treat holiday, early-close, maintenance, and exceptional schedules as dated profile data with source, version, and validity. Exness holiday data is only an example of such an override source; other brokers require their own validated sources.
7. **Risk units must remain portable.** Spread, stop distance, tick value, projected margin, commission, swap, and volume calculations must use the active symbol/account specifications. Where a strategy threshold is denominated in broker-dependent points or account currency, the policy must state how it is normalized or supplied per profile. Do not copy an Exness XAUUSD point value, contract size, leverage, or margin assumption to another broker.
8. **Unknown is not a guessed profile.** If the connected broker/server/symbol has no valid profile or required metadata is missing, mark the affected capability UNKNOWN/INVALID and fail closed for new exposure that depends on it. Continue protective management of existing EA-owned positions wherever the platform provides safe, valid operations. Emit a diagnostic that identifies the missing profile field; never silently substitute Exness settings.

## 3. Profile layering

Keep these concerns separate:

- **Broker/account identity:** live runtime observations from MT5.
- **Broker time policy:** server timezone, historical offset/DST rules, source, version, and validity interval.
- **Broker/symbol mapping:** logical strategy instrument to actual broker symbol.
- **Symbol trading specification:** live tick/point/contract/volume/trade properties.
- **Broker/symbol schedule:** weekly trading sessions plus dated exceptions.
- **Strategy policy:** Owner-approved trading-day boundary, session eligibility, spread/margin policy, Friday handling, and risk rules.

A profile may provide broker-specific facts, but it must not override Owner-approved strategy policy. The same strategy policy should produce equivalent decisions when supplied with equivalent normalized market events and equivalent instrument economics across supported brokers.

## 4. Cross-broker acceptance requirements

B1 is not considered portable based solely on a successful Exness smoke test. The test plan must include:

- At least two distinct validated broker profiles with different server-time policies. Include both a DST-changing and a fixed-offset policy when both profile types are within the supported broker scope; the minimum of two distinct profiles is mandatory and never optional.
- A profile with a server-time transition and historical replay around the transition.
- Symbol alias/suffix mapping and different digits, point, tick-size, contract-size, and volume-step specifications.
- Different account currencies, leverage values, and margin modes where supported.
- Distinct regular symbol sessions and at least one dated holiday/early-close override.
- Unknown broker, unknown server, unsupported symbol, stale profile, and missing timezone/schedule metadata paths.
- Determinism: the same normalized event stream, strategy configuration, and versioned profile inputs must produce the same day/session/guard inputs in live replay and Strategy Tester.

The independent audit team should verify that no Exness identity, UTC+0, XAUUSD contract, rollover time, or holiday assumption has leaked into universal strategy logic or defaults.

## 5. Effect on the existing B1 proposal

This addendum remains the architecture authority for cross-broker portability. Earlier status statements about G-02/G-06/G-21 are historical and superseded by Owner-approved decisions incorporated through ADR-002-A09/A10/A11.

- Section 13 remains an Exness sample-profile evidence note only.
- G-02 is APPROVED AND INCORPORATED via A09: UTC trading-day basis, 00:00:00 UTC inclusive, historical broker-time conversion only through validated versioned profiles.
- G-06 is APPROVED AND INCORPORATED via A10/A11: London/New York weekday union, spread caps and projected margin floor, with gold spread normalized by quote currency and price-mass unit to USD/oz.
- G-21 is APPROVED AND INCORPORATED via A09/A11: pre-break block/flatten trigger, holiday/early-close handling, active-symbol EA-owned position scope, and DAILY_LOCK UNKNOWN disposition.
- A11 supersedes earlier A09 wording wherever Friday entry-block timing, Friday CLOSED/early-close handling, session weekdays, UNKNOWN daily-loss action or cost allocation differs.
- A11 supplements A10's spread policy wherever quote-mass-unit normalization is concerned.
- G-01 remains independently OPEN and gates activation of the ATR-relative spread test.
- Exness-specific observations do not establish universal broker timezone, holiday, symbol, contract, account or execution assumptions.
- These decisions do not alter parameters, optimizer ranges/steps or CSV schema and do not authorize B1 source implementation before PR acceptance.
## 6. Implementation gate

Before `build/b1-account-clock` begins, the B1 implementation plan must include:
1. A broker-profile schema and versioning/validation contract.
2. A profile-resolution strategy that does not make Exness mandatory.
3. A logical-to-actual symbol mapping contract.
4. A server-time-to-UTC adapter contract for each supported profile.
5. Unknown/stale/conflicting-profile behavior.
6. Cross-broker test fixtures that do not hardcode Exness as the only valid case.

**Current disposition:** ARCH-01/A08 and G-02/A09, G-06/A10–A11, and G-21/A09–A11 are APPROVED AND INCORPORATED. Exness remains a sample development profile only. G-01 remains OPEN independently. PR #8 remains subject to independent re-audit and acceptance before B1 source implementation.
