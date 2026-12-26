# Internal Technical Review — PR #8 (B1 Account & Clock)

- **Review date:** 2026-12-24
- **Repository:** `yudhaforex88-cmyk/goldscalper-ea`
- **Pull request:** [#8 — Docs: draft B1 Account & Clock specification and Owner decision pack](https://github.com/yudhaforex88-cmyk/goldscalper-ea/pull/8)
- **Base branch:** `docs/g22-document-control`
- **Base SHA:** `3d7bf1c193992c21afb48b4eb1d128478646c29a2dfaacd7894ce3d0964f90ac`
- **Head branch:** `docs/b1-account-clock-design`
- **Audited Head SHA:** `ba369ef2c0ab92adb763f2e1d722c7e39e857a411d83648a058cad768ffb8a11`
- **Review type:** Internal Technical Review — Two-Chat Separation
- **Scope:** Documentation/specification and governance changes in PR #8. This report is not an external or third-party independent audit.

## 1. Executive verdict

**NOT READY FOR ACCEPTANCE — HOLD PR #8 pending remediation and re-review.**

The review identified **2 MEDIUM findings (both OPEN)**. No Critical or High findings were identified in the reviewed scope.

The PR is documentation-oriented. Its successful CI checks do not establish MetaEditor compilation, MT5 runtime behavior, Strategy Tester results, or cross-broker runtime correctness. Those remain separate implementation/validation gates and are not claimed as passed by this review.

## 2. Scope and method

The review used the exact Base SHA and Head SHA stated above, inspected the PR diff and relevant files at the audited Head SHA, and cross-checked the B1 specification against ADR-002 and the current amendment/governance context.

Key documents inspected included:

- `goldscalper-ea/docs/adr-002-alur-logika.md`
- `goldscalper-ea/docs/amendments/ADR-002-A11-weekly-break-daily-unknown-gold-spread-units.md`
- `goldscalper-ea/docs/superpowers/specs/2026-12-24-b1-account-clock-specification.md`
- `goldscalper-ea/docs/governance/build-audit-chat-operating-model.md`
- `goldscalper-ea/docs/governance/project-roles-and-workflow.md`
- `goldscalper-ea/docs/governance/document-control-and-source-of-truth.md`

The review is evidence-based and limited to the state of the repository at the audited Head SHA. It does not certify unexecuted tests.

## 3. Findings summary

| ID | Severity | Status | Area |
|---|---|---|---|
| AUD-PR8-01 | MEDIUM | OPEN | Spread-unit dimensional consistency |
| AUD-PR8-02 | MEDIUM | OPEN | Stale/inconsistent ADR summary and provisional text |

**Counts:** Critical 0 · High 0 · Medium 2 · Low 0.

## 4. Detailed findings

### AUD-PR8-01 — MEDIUM — OPEN
**Spread point conversion mixes normalized and native price units**

**Affected locations**
- `goldscalper-ea/docs/superpowers/specs/2026-12-24-b1-account-clock-specification.md`, approximately lines 186–190.
- `goldscalper-ea/docs/adr-002-alur-logika.md`, §5.5, approximately lines 206–209.

**Evidence**

The B1 specification normalizes spread into USD per troy ounce, then specifies:

```
spread_points = normalized_spread_price / SYMBOL_POINT
spread_cap_points = 0.30 / SYMBOL_POINT
```

ADR-002 §5.5 correctly describes `spread_price = Ask - Bid` in the active symbol's native quote-price units and derives raw spread points from `spread_price / SYMBOL_POINT`. However, it also derives `spread_cap_points = normalized_cap_price / SYMBOL_POINT` without first converting the normalized USD/oz cap back into the active symbol's native quote-price units.

`SYMBOL_POINT` is denominated in the active symbol's native quote-price units. It cannot be used directly as a divisor for a value already normalized to USD per troy ounce unless those units are identical.

**Illustrative dimensional example**

For a symbol quoted in USD per gram with `SYMBOL_POINT = 0.01 USD/gram`, a native spread of USD 0.01/gram is one native point. After normalization, that spread is approximately USD 0.310.../troy ounce. Dividing the normalized value by the native USD/gram point produces a numerically different quantity and does not represent native symbol points.

**Expected behavior**

- Perform the absolute spread acceptance comparison in the normalized USD/troy-ounce domain.
- Calculate native spread points from the unnormalized native spread: `(Ask - Bid) / SYMBOL_POINT`.
- If a point representation of the normalized cap is required, convert the cap back into the active symbol's native quote-price units before dividing by `SYMBOL_POINT`.
- Keep normalized monetary values and native symbol points explicitly distinguished in names, units, and telemetry.

**Impact**

Spread-point telemetry and any threshold derived from it can be misrepresented for non-USD/oz quote conventions. If the derived point value is used in a decision path, the dimensional error can also produce incorrect spread-gate behavior across brokers/symbol specifications.

**Recommendation**

Correct the dimensional contract in the B1 specification and ADR-002 §5.5 together. Ensure A11 and any derivative implementation notes use the same definitions. Do not change the Owner-approved absolute cap of USD 0.30/oz as part of this correction.

**Owner decision required:** No, provided the change is limited to unit correctness and does not alter the approved threshold or strategy policy.

**Acceptance tests**
1. USD/oz symbol: verify normalized absolute comparison and native points.
2. USD/gram symbol: verify native points remain based on USD/gram while normalized comparison uses USD/oz.
3. USD/kg symbol: verify mass conversion and native-point representation independently.
4. Non-USD quote currency: verify currency conversion and native-point representation independently.
5. Missing, stale, invalid, or conflicting conversion metadata: normalized result is UNKNOWN and new exposure is blocked.
6. Assert that normalized USD/oz values are never divided by native `SYMBOL_POINT` without an explicit conversion back to native quote-price units.

### AUD-PR8-02 — MEDIUM — OPEN
**ADR-002 §11 and summary retain stale provisional statements inconsistent with incorporated A11 policy**

**Affected locations**
- `goldscalper-ea/docs/adr-002-alur-logika.md`, §11, approximately lines 390–397.
- `goldscalper-ea/docs/adr-002-alur-logika.md`, G-06 summary in approximately line 409.
- Cross-reference: ADR-002 §5.5 and amendment A11.

**Evidence**

ADR-002 §11 retains statements framed as “not yet in docs” / “confirm before B3” and older session/Friday summaries. The G-06 summary still describes the USD 0.30/oz absolute cap as applying only to USD-quoted XAUUSD.

That summary is stale relative to the incorporated A11 policy and current ADR-002 §5.5, which define normalization for supported gold symbols using quote-currency and price-mass-unit metadata. A11 records the Owner-approved all-supported-gold-symbol scope. The ADR therefore contains newer normative text alongside older provisional/summary wording that can be read as contradictory.

**Expected behavior**

Update or clearly supersede stale provisional items and summary statements so that the current ADR consistently reflects incorporated A09–A11 policy. Preserve genuinely open decisions and historical amendment records; do not erase historical context or expand approval beyond the Owner's decisions.

**Impact**

Implementers may interpret stale provisional language as a current restriction or may implement only the older USD-quoted XAUUSD case, contrary to the incorporated cross-broker normalization policy.

**Recommendation**

Synchronize ADR-002 §11 and §12–§13 summaries with §5.5 and A09–A11. Cross-check the decision register, open-items index, and B1 specification for matching status and wording. Keep historical amendment history append-only.

**Owner decision required:** No, if this is documentation synchronization only and does not alter the approved strategy or expand the Owner-approved scope.

**Acceptance tests**
1. No current ADR summary says the USD 0.30/oz cap applies only to USD-quoted XAUUSD when the incorporated rule covers all supported gold symbols after normalization.
2. No superseded “not yet in docs” or “confirm before B3” statement remains presented as a current unresolved requirement for decisions already incorporated by A09–A11.
3. Genuinely OPEN decisions remain explicitly OPEN and are not silently closed.
4. ADR-002 §5.5, §11, §12, §13, A09–A11, decision register, open-items index, and B1 specification agree on the current status and scope.

## 5. Validation and evidence status

| Gate / evidence | Result | Notes |
|---|---|---|
| Exact Base SHA / Head SHA identified | VERIFIED | Review anchored to the SHAs recorded above. |
| PR diff and relevant documentation inspected | VERIFIED | Documentation/specification and governance scope. |
| GitHub Actions push check | SUCCESS | Exact audited Head SHA. |
| GitHub Actions pull_request check | SUCCESS | Exact audited Head SHA. |
| Branch protection / required-check configuration | NOT VERIFIED | Repository endpoint access returned HTTP 403; configuration was not independently established. |
| Formal non-author reviewer approval | NOT VERIFIED | No qualifying approval evidence verified during this review. |
| MetaEditor compile | NOT TESTED | Not evidenced by this documentation PR review. |
| MT5 runtime / parity | NOT TESTED | Not evidenced by this documentation PR review. |
| Strategy Tester | NOT TESTED | Not evidenced by this documentation PR review. |
| Cross-broker runtime | NOT TESTED | Not evidenced by this documentation PR review. |

**Evidence boundary:** CI success is repository automation evidence only. It is not proof of MetaEditor compilation, MT5 runtime parity, Strategy Tester performance, or cross-broker behavior.

## 6. Required remediation and re-review criteria

Before acceptance of PR #8:

1. Resolve AUD-PR8-01 in both the B1 specification and ADR-002 §5.5, with explicit native-versus-normalized units.
2. Resolve AUD-PR8-02 by synchronizing ADR-002's current summary/provisional text with incorporated A09–A11 decisions.
3. Add or update focused acceptance tests and documentation examples for the dimensional conversion rules.
4. Commit the remediation through Build Chat and provide the new exact Base SHA and Head SHA to Audit Chat.
5. Re-review the new exact Head SHA. Findings remain OPEN until independently verified as fixed.
6. Verify required branch protection/check settings and obtain any formal non-author approval required by repository rules before merge.

MetaEditor/MT5 and cross-broker validation remain separate B1 implementation gates; they must not be represented as completed based solely on this documentation review.

## 7. Final recommendation

**HOLD — do not accept or merge PR #8 at the audited Head SHA.**

The two MEDIUM findings are documentation-level but materially affect the correctness and implementability of cross-broker spread policy. Once both are remediated, submit the new exact Head SHA for re-review. Project Owner retains all strategy, risk-acceptance, project-acceptance, merge, and release decisions.

---

*Prepared by Audit Chat under the Internal Technical Review — Two-Chat Separation model. This report records technical findings and evidence; it is not an Owner acceptance decision or an external third-party audit.*
