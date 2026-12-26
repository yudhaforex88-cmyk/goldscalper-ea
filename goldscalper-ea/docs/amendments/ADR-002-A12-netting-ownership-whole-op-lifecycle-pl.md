# ADR-002-A12 — Netting Ownership and Whole-OP Lifecycle P/L

**Decision date:** 2026-12-25  
**Owner:** Project Owner  
**Status:** APPROVED AND INCORPORATED INTO ADR-002  
**Reference:** PR #8 — Owner Decision Pack, reviewed baseline HEAD `d408fc80c6313f473623c4b2efab3ee27f6859cf5190978547f5361cbec29200`  
**Findings:** F-01 (netting account ownership); F-02 (partial-exit / whole-OP lifecycle P/L)  
**Normative authority:** ADR-002 remains the sole normative source.

## 1. Owner approval and relationship to A11

The Project Owner approved the exact F-01 and F-02 decisions in the 2026-12-25 handoff. This is a later, more detailed decision record for the F-01/F-02 scope in PR #8. Preserve ADR-002-A11 unchanged as historical evidence. A12 does not rewrite or revoke A11's 2026-12-24 approval record; A12 is the controlling current decision for F-01 netting-account ownership and refines/supersedes the earlier, less-detailed DAILY_FLATTEN accounting wording for F-02. A11 provisions for its other findings remain unchanged.

A12 approval does not close findings on behalf of Audit Chat, authorize source implementation, authorize PR merge, or authorize release. The documentation and test-design changes must be independently checked by Audit Chat against the exact resulting SHA.

## 2. F-01 — netting account ownership

**Approved decision: Option B — Exclusive Symbol Ownership.**

1. Validate the MT5 account margin mode during initialization and classify the position-accounting model. Preserve `ACCOUNT_MARGIN_MODE_RETAIL_HEDGING` behavior unchanged; apply exclusive symbol ownership to netting modes `ACCOUNT_MARGIN_MODE_RETAIL_NETTING` and `ACCOUNT_MARGIN_MODE_EXCHANGE`.
2. A netting-mode account may be used only when each managed symbol is exclusively controlled by GoldScalper.
3. Before resuming management of an existing managed position, validate ownership continuity from stable position identifiers and the relevant deal history. A Magic Number by itself is not proof that GoldScalper owns the aggregate netting volume.
4. Maintain ownership tracking using stable position identifiers and deal history. Monitor external trade transactions that affect each managed netting symbol.
5. Manual trades and trades from other EAs must not share a managed netting symbol. Any such external transaction affecting the managed symbol makes ownership MIXED or UNKNOWN; do not infer an EA-owned sub-volume from the aggregate net position.
6. If MIXED or UNKNOWN ownership is detected:
   - Block new exposure and pending fills for the affected symbol.
   - Do not close, partially close, reverse, or modify the aggregate position.
   - Do not calculate or close an assumed GoldScalper-owned volume.
   - Preserve existing broker-side protective orders without changing them.
   - Emit a critical diagnostic identifying the affected symbol and ownership failure.
   - Require Project Owner/operator intervention.
7. Resume normal operation only after the symbol is flat and exclusive GoldScalper ownership has been re-established and validated. Do not silently fall back to hedging-style ownership assumptions.

## 3. F-02 — whole-OP lifecycle P/L reconstruction

**Approved decision: Option A — Whole OP Lifecycle P/L.**

For `DAILY_FLATTEN`, evaluate the complete economic result of each OP lifecycle, not merely the remaining open volume:

`Whole OP Net P/L = Realized Trade P/L + Remaining Floating P/L + Realized Swap + Current Position Swap + Attributable Commissions + Attributable Fees`

Requirements:

1. Use stable `POSITION_IDENTIFIER` / `DEAL_POSITION_ID` values and an explicit OP-to-position mapping. The mapping must uniquely identify every position identifier and deal included in the OP lifecycle.
2. Include realized profit/loss from every partial exit and other realized exit deal mapped to the OP.
3. Include floating profit/loss for the remaining open volume.
4. Include realized swap recorded on deals for volume already exited and current position swap for the remaining open volume. Keep these ledgers distinct so the same swap is not counted twice.
5. Include attributable entry and exit commissions and fees already charged, including partial exits. Count each deal accounting component exactly once.
6. Preserve broker-reported signs. Do not invert, normalize away, or infer commission/fee sign conventions.
7. Do not include hypothetical future closing costs or costs not yet charged.
8. If deal history is incomplete, the OP-to-position mapping is not unique, or any commission/fee/swap component cannot be attributed reliably, classify the whole-OP result as UNKNOWN. Do not substitute remaining-volume P/L.
9. Apply the disposition only when F-01 ownership for the relevant position is verified. F-01 MIXED/UNKNOWN ownership protection takes precedence: do not close or modify an aggregate netting position whose ownership is MIXED/UNKNOWN, even if the accounting result is UNKNOWN.

`DAILY_FLATTEN` disposition for a verified GoldScalper-owned OP remains:

- Net P/L < 0: CLOSE.
- Net P/L = 0: DO NOT CLOSE under the losing-OP rule.
- Net P/L > 0: DO NOT CLOSE under the losing-OP rule.
- Net P/L = UNKNOWN: CLOSE, unless the F-01 ownership guard is MIXED/UNKNOWN, in which case do not modify the aggregate position and require Owner/operator intervention.

**Required arithmetic example:** realized partial-exit trade P/L +100, remaining floating P/L -80, realized swap -2, and attributable commissions/fees -15 produce whole-OP net P/L **+3**. The remaining-volume-only result of -97 is incorrect.

## 4. Acceptance and scope

The documentation and test scenarios must cover F01-AC01–F01-AC10 and F02-AC01–F02-AC12 as listed in the 2026-12-25 Owner handoff and synchronized into the B1 specification and `tests/scenarios.md`.

This amendment authorizes documentation and test-design remediation only. It does not authorize MQL5 source changes, parameter/inventory changes, optimizer range/step changes, CSV schema changes, unrelated G-01–G-30 decision changes, PR merge, or release.

**Owner approval record:** explicit final decision in the 2026-12-25 PR #8 Owner Decision & Remediation Handoff.