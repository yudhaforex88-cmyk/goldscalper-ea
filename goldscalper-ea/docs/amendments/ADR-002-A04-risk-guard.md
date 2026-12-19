# ADR-002-A04 — Risk drawdown ownership and Friday guard separation

**Status:** Proposed amendment; not effective until strategy-owner approval and incorporation into ADR-002.  
**Date:** 2026-12-19  
**Findings:** L-05, L-07

## Evidence boundary

ADR-002 §6 refers to a DD multiplier table in `parameters.md`, while §8 labels DD tiers as locked and `Constants.mqh` contains no complete DD-tier thresholds or hysteresis values. This is a circular/ambiguous source reference, not authority to invent missing values. ADR-002 §5.5 combines Friday entry blocking after 19:00 GMT with flattening before broker close under one `FRIDAY_CLOSE` guard.

## A04.1 Single owner for drawdown policy

- ADR-002 §6 must be the sole normative location for the DD tier table, threshold boundaries, multiplier mapping, hysteresis, and equity-peak policy.
- `parameters.md` may reproduce a read-only summary and link to ADR-002 §6; it must not define a second table.
- `Constants.mqh` is an implementation mirror generated/validated against the approved ADR-002 values. It is not the strategy authority.
- Until all tier thresholds and hysteresis values are explicitly approved, do not compute or publish a complete DD multiplier table and do not fabricate a hash representing it.
- The existing 100/75/50/25% labels are multipliers, not enough information to infer the DD threshold boundaries.

## A04.2 Friday guard separation

Proposed separation into two independently evaluated conditions from one immutable tick/session snapshot:

1. `FRIDAY_ENTRY_BLOCK`: blocks new entry and pending fill after the stated 19:00 GMT boundary.
2. `FRIDAY_FLATTEN`: triggers closing all open positions at the defined offset before the broker's Friday market close.

The flatten evaluator needs a broker-specific market-close timestamp for the relevant symbol/session. It must not infer that timestamp from a fixed GMT constant. Entry blocking and flattening may both be active; flattening remains permitted and cannot be blocked by the entry guard.

RiskGate may aggregate entry/fill guard bits. ExitManager consumes the flatten condition directly. One snapshot/time source must feed both so a tick cannot observe contradictory session times.

## L-05/L-07 disposition

- L-05: central ownership proposed; exact thresholds, hysteresis, and peak adjustments remain OPEN.
- L-07: separate entry block and flatten conditions proposed; broker close-time acquisition and holiday/session handling require explicit contract and tests.

## Acceptance tests

1. No DD multiplier can be selected when the threshold table is incomplete or unapproved.
2. parameters.md and Constants.mqh cannot silently override ADR-002 §6.
3. At 19:00 GMT Friday, new entries are blocked independently of the broker-close flatten time.
4. Flattening executes at the configured broker-close offset and remains executable when entry guards are active.
5. One tick snapshot produces consistent entry and exit guard decisions.
