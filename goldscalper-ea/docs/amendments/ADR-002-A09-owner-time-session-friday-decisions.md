# ADR-002-A09 — Owner Time, Session and Friday Decisions

**Decision date:** 2026-12-24  
**Owner:** Project Owner / Strategy Owner  
**Status:** G-02 and G-21 APPROVED AND INCORPORATED; G-06 PARTIALLY APPROVED and remains OPEN  
**Normative source:** `docs/adr-002-alur-logika.md`  
**Tracking source:** `docs/decisions/strategy-decision-register.md`

## 1. Owner disposition

The Project Owner explicitly accepted the recommendations for G-02 and G-21 and the identified G-06 subdecisions. This amendment records only the exact scope listed below. Missing G-06 numeric thresholds and failure policies remain OPEN and are not inferred.

## 2. G-02 — APPROVED AND INCORPORATED

1. The EA trading-day calendar basis is UTC.
2. The trading day changes at 00:00:00 UTC, inclusive for the new UTC calendar date; the trading-day key is the UTC calendar date.
3. Broker server time is normalized only through an explicit, validated, versioned broker profile covering the historical event date and applicable DST/offset transitions. Broker/server names and workstation timezone do not prove an offset.
4. Missing, stale, conflicting or ambiguous time policy produces UNKNOWN; do not substitute Exness or another broker's data. Block new exposure requiring unresolved time identity and preserve safe protective management of existing EA-owned positions.
5. Broker swap rollover is separate and must not reset daily counters, release DAILY_LOCK, or change the EA trading-day key.
6. Capture TimeCurrent once per tick as the authoritative market-event timestamp. Tester replay with the same historical server-time stream and profile version must be deterministic; TimeGMT must not be used to infer historical server offsets.
7. G-09 retains ownership of cash-flow and equity-baseline treatment.

## 3. G-06 — PARTIALLY APPROVED; overall status remains OPEN

**Approved subdecisions:**
- London session: 08:00 inclusive–17:00 exclusive, Europe/London.
- New York session: 08:00 inclusive–17:00 exclusive, America/New_York.
- Session eligibility is the union of both windows. Each timezone uses independent, versioned DST rules. The combined state remains ACTIVE while either window is active. Session-end pending cancellation occurs only when the combined state changes ACTIVE to OFF.
- Relative spread is `(Ask - Bid) / ATR_M5`, with maximum `<= 0.25` and equality accepted, only when G-01 ATR M5 definition is approved and the runtime value is valid.
- Projected margin level (%) from OrderCheck for the exact candidate request is the selected controlling metric.

**Still OPEN:**
1. Absolute spread hard cap in points of the active broker symbol and its equality/rejection boundary.
2. Numeric minimum projected margin level (%) and its equality boundary.
3. Behavior when ATR M5 is missing or invalid, including whether absolute-only evaluation is permitted.
4. Behavior when OrderCheck is unavailable or returns invalid projected margin data.

No XAUUSD point threshold, contract property, or broker-specific numeric default is generalized from Exness. G-06 remains OPEN until all remaining items above are explicitly approved and incorporated.

## 4. G-21 — APPROVED AND INCORPORATED

1. Friday entry block is 19:00 UTC. From that event, new OP1 entries and pending fills are blocked.
2. GoldScalper virtual pending OP2/OP3 are cancelled at the earlier of the 19:00 UTC entry-block event or the Friday flatten trigger if the flatten trigger occurs earlier. Cancellation takes precedence over a fill on the same tick.
3. Friday flatten applies only to GoldScalper-owned positions on the active managed symbol, identified by Magic Number/ownership key and symbol. Manual positions and positions belonging to another EA are excluded.
4. Friday flatten triggers 60 minutes before the validated actual Friday close of the active broker symbol. The 60-minute offset is fixed and is not an optimizer input. Weekly symbol sessions and dated holiday/early-close overrides must be resolved from validated broker/symbol data.
5. If the close schedule is missing, stale or conflicting, block new entries and pending fills, preserve protective management, emit a critical diagnostic, and require a valid schedule override. Do not invent an emergency close timestamp; any emergency fallback requires another Owner decision.
6. DAILY_LOCK classifies a position as losing only when per-position net P/L is strictly below zero after floating profit, swap, and allocated commission/fees. Net P/L >= 0 does not meet the losing-OP criterion. Incomplete/unverifiable cost allocation is UNKNOWN and costs must not be silently omitted.
7. G-09 continues to govern deposits, withdrawals, credits, balance adjustments, and equity-baseline treatment.

## 5. Implementation and scope boundary

- ADR-002 §4.1 and §5.5 contain the normative G-02/G-21 rules and approved G-06 subdecisions.
- G-02 and G-21 are recorded as INCORPORATED in the canonical decision register.
- G-06 is recorded as OPEN with partial approval traceability.
- This amendment does not close G-06, authorize B1 source implementation, alter MQL5 source, parameter ranges, optimizer steps, or CSV schema.
- `docs/open-items.md`, the B1 specification, implementation roadmap, and continuity checkpoint are synchronized as derivative documents.

**Owner approval record:** explicit Project Owner response “setuju” following presentation of the exact G-02/G-21 recommendations and bounded G-06 recommendations, recorded on 2026-12-24.