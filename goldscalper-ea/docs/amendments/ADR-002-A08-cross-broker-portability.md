# ADR-002-A08 — Cross-Broker Portability

**Decision ID:** ARCH-01  
**Status:** APPROVED AND INCORPORATED  
**Approval date:** 2026-12-24  
**Owner:** Project Owner  
**Normative destination:** ADR-002 §3.4, §9 (B1), §10  
**Scope:** architecture and engineering portability; not a trading-strategy parameter decision.

## 1. Approved Owner decision

GoldScalper EA is intended to operate across MetaTrader 5 brokers. Exness is only a sample broker/environment for development, smoke testing, and evidence collection. Exness is not the target-broker restriction, universal broker model, or normative strategy assumption.

The EA must not require an Exness company/server identity, infer broker behavior from a broker/server label, or use Exness-specific time, rollover, holiday, symbol, contract, leverage, margin, or trading-session values as universal defaults. Support for a broker is conditional on a validated profile and the runtime capabilities required by the EA; this decision does not claim that every broker can be used safely without profile validation.

## 2. Binding architecture requirements

1. **Runtime discovery:** read available account and symbol facts from the connected MT5 terminal. Preserve raw broker/company/server identity as observations; do not treat identity strings as proof of timezone, DST, contract specifications, or trading rules.
2. **Versioned broker profiles:** broker-specific metadata is data/configuration, not strategy logic. Each profile must have an explicit key/version, identity match rules, source, review date, and validity interval. Adding or updating a profile must not require changing the strategy rules.
3. **Time policy:** resolve server-time-to-UTC conversion only through an explicit, validated, historical-date-aware policy, including applicable DST transitions. Never infer offsets from server names or use the workstation's current timezone as a substitute. The strategy's calendar basis and boundaries remain Owner-controlled and broker-neutral.
4. **Instrument mapping and discovery:** resolve the strategy's logical instrument to the actual broker symbol by explicit mapping/configuration. Support broker-specific suffixes/prefixes where configured. Discover point, digits, tick size/value, contract size, volume min/max/step, calculation/trade modes, and other required properties from the active symbol; do not assume all gold symbols are named XAUUSD or share identical economics.
5. **Sessions and exceptions:** regular trading sessions must be resolved for the actual selected broker symbol. Holidays, early closes, maintenance periods, and other exceptional schedules require dated, sourced, versioned overrides. A sample broker's calendar is not transferable to another broker.
6. **Portable risk units:** spread, stop distance, tick value, projected margin, commission, swap, and volume calculations must use the active account and symbol specifications. A policy expressed in broker-dependent points or account currency must explicitly define normalization or profile-specific inputs.
7. **Unknown/stale/conflicting metadata:** mark the affected capability UNKNOWN/INVALID. Do not silently substitute Exness or another broker's values. Block new exposure whenever required profile facts are unresolved; continue protective management of existing EA-owned positions wherever the platform still provides safe, valid operations. Diagnostics must identify the missing, stale, or conflicting profile field.
8. **Strategy-policy separation:** a broker profile supplies broker facts; it cannot override Owner-approved strategy policy. Equivalent normalized market events and equivalent instrument economics, processed under the same strategy configuration and policy version, must produce equivalent strategy decisions across supported broker profiles.

## 3. Cross-broker acceptance gate

A successful Exness smoke test alone does not establish portability. B1 acceptance must include, at minimum:

- Two distinct broker profiles with different server-time policies, including a DST-changing profile and a fixed-offset profile where available.
- Historical replay around a server-time/DST transition.
- Logical-symbol mapping including a broker suffix/prefix and different point/digits/tick/contract/volume-step specifications.
- Different account currencies, leverage values, and margin modes where supported.
- Different weekly symbol sessions and at least one dated holiday/early-close override.
- Unknown broker/server, unsupported symbol, stale profile, conflicting profile, and missing time/schedule metadata failure paths.
- Deterministic results for the same normalized event stream, strategy configuration, and versioned profile inputs in live replay and Strategy Tester.
- Independent audit evidence that no Exness identity or sample-specific constant has leaked into universal strategy logic/defaults.

## 4. Decision boundaries

This approval is limited to architecture portability. It does **not** approve or close G-02, G-06, or G-21; select a trading-day basis or boundary; approve London/New York session hours; set spread or margin thresholds; determine Friday entry-block or flatten timing; change symbol-specific strategy intent; change parameters, CSV schema, or risk policy; or authorize B1 source implementation.

The existing B1 prerequisites remain in force. G-02, G-06, and G-21 must be separately resolved and incorporated before B1 implementation begins.

## 5. Traceability

- Owner confirmation: conversation approval on 2026-12-24.
- Normative text: goldscalper-ea/docs/adr-002-alur-logika.md §3.4, §9 (B1), and §10.
- Supporting design note: goldscalper-ea/docs/superpowers/specs/2026-12-24-b1-cross-broker-portability-addendum.md.
- Decision register: goldscalper-ea/docs/decisions/strategy-decision-register.md, Architecture Decisions / ARCH-01.
- This decision is architectural and does not alter any G-01 through G-30 strategy decision status.
