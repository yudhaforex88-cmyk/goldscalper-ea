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
4. **Strategy time policy is broker-neutral.** The Owner-selected trading-day calendar/boundary, London/New York session windows, Friday entry-block rule, and other strategy time rules must be stated in the strategy's chosen time basis (for example UTC or named civil timezones), not in Exness server time. Each broker adapter converts its server timestamps into that basis. G-02 remains OPEN until the Owner approves the calendar basis and exact boundary.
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

- At least two distinct broker profiles with different server-time policies, including a DST-changing policy and a fixed-offset policy where available.
- A profile with a server-time transition and historical replay around the transition.
- Symbol alias/suffix mapping and different digits, point, tick-size, contract-size, and volume-step specifications.
- Different account currencies, leverage values, and margin modes where supported.
- Distinct regular symbol sessions and at least one dated holiday/early-close override.
- Unknown broker, unknown server, unsupported symbol, stale profile, and missing timezone/schedule metadata paths.
- Determinism: the same normalized event stream, strategy configuration, and versioned profile inputs must produce the same day/session/guard inputs in live replay and Strategy Tester.

The independent audit team should verify that no Exness identity, UTC+0, XAUUSD contract, rollover time, or holiday assumption has leaked into universal strategy logic or defaults.

## 5. Effect on the existing B1 proposal

This addendum governs interpretation of the existing B1 specification wherever broker-specific sample details could be mistaken for universal requirements:

- Section 13 is an **Exness sample-profile evidence note only**.
- Section 13.2's UTC+0 statement applies only to the Exness sample profile. The proposed UTC 00:00 strategy-day basis remains a broker-neutral Owner decision candidate, not an approved rule.
- Section 13.4's schedule/holiday examples apply only to the Exness sample profile. The generic implementation must query and validate each active broker/symbol schedule.
- Any reference to XAUUSD must be understood as an example logical instrument or Exness sample symbol unless the Owner separately approves a strategy-wide instrument contract.
- Exness-specific observations do not approve G-02, G-06, G-21 or any numeric risk threshold.

The architecture decision in this addendum is approved by the Project Owner and incorporated normatively through docs/amendments/ADR-002-A08-cross-broker-portability.md and ADR-002 §3.4, §9 (B1), and §10. It does not approve or close G-02, G-06, or G-21; does not set strategy thresholds; does not change parameters or CSV schema; and does not authorize B1 source implementation. ADR-002 remains the sole normative source.

## 6. Implementation gate

Before `build/b1-account-clock` begins, the B1 implementation plan must include:
1. A broker-profile schema and versioning/validation contract.
2. A profile-resolution strategy that does not make Exness mandatory.
3. A logical-to-actual symbol mapping contract.
4. A server-time-to-UTC adapter contract for each supported profile.
5. Unknown/stale/conflicting-profile behavior.
6. Cross-broker test fixtures that do not hardcode Exness as the only valid case.

**Current disposition:** ARCH-01/A08 is APPROVED AND INCORPORATED as an architecture requirement. Exness remains a sample development profile only. G-02, G-06 and G-21 remain OPEN and independently block B1 implementation until resolved.
