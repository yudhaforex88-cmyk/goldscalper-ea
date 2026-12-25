# Technical Re-Audit Report — GoldScalper EA PR #8

**Audit date:** 2026-12-25  
**Repository:** `yudhaforex88-cmyk/goldscalper-ea`  
**PR:** #8  
**Base branch:** `docs/g22-document-control`  
**Base SHA:** `3d7bf1c193992c21afb48b4eb1d128478646c29a2dfaacd7894ce3d0964f90ac`  
**Head branch:** `docs/b1-account-clock-design`  
**Exact reviewed Head SHA:** `3f251457e65a2092868529883cf552113e849cdb41d53f2beda93e27f64081fe`

## 1. Executive disposition

**Audit verdict: VERIFIED WITH BLOCKING CI/GOVERNANCE GATES.**

Both previously open documentation findings are verified as remediated at the exact reviewed Head SHA:

- `AUD-PR8-F01-F02-01`: VERIFIED / CLOSED.
- `AUD-PR8-F01-F02-02`: VERIFIED / CLOSED.

This verdict is limited to the two findings and the evidence enumerated below. It is not PR approval, merge authorization, or authorization to begin B1 source implementation.

## 2. Exact-SHA and remediation scope

The exact Base SHA and Head SHA above were used for review. The two remediation commits are:

- `d45e7871e8930d9f89c4e96b7f8dcdcaab2c7e9adbd2773ca0263208b834dfd6`
- `3f251457e65a2092868529883cf552113e849cdb41d53f2beda93e27f64081fe`

Commit diffs confirm only these two files changed across the remediation commits:

1. `goldscalper-ea/docs/superpowers/specs/2026-12-24-b1-account-clock-specification.md`
2. `goldscalper-ea/docs/adr-002-alur-logika.md`

No source code, strategy parameters, optimizer ranges/steps, parameter inventory, or CSV schema changes were included in those two commits. The declared unchanged supporting documents and test scenarios were checked against the reviewed Head snapshot.

## 3. Finding-by-finding results

### AUD-PR8-F01-F02-01 — Decision-summary heading and dates

**Result: VERIFIED / CLOSED.**

The B1 specification separates:

- G-02/G-06/G-21 decisions incorporated through A09/A10/A11, approved 2026-12-24.
- F-01/F-02 decisions incorporated through A12, approved 2026-12-25.

The approval references, dates, headings, and normative ADR references are consistent in the inspected summary sections. Owner decision substance is retained.

### AUD-PR8-F01-F02-02 — DAILY_FLATTEN A11 supersession

**Result: VERIFIED / CLOSED.**

ADR-002 §5.5 explicitly identifies A11 as historical evidence and A12 as the current normative accounting basis for F-02. The B1 specification points to ADR-002 §5.5 and labels the earlier accounting wording as historical/refined by A12.

The current formula is:

`Whole OP Net P/L = Realized Trade P/L + Remaining Floating P/L + Realized Swap + Current Position Swap + Attributable Commissions + Attributable Fees`

The example `+100 - 80 - 2 - 15 = +3` is consistent with the stated formula and demonstrates why remaining-volume-only P/L is insufficient.

The ADR requires:
- all realized partial-exit trade P/L;
- floating P/L on remaining volume;
- realized swap on exited volume;
- current position swap on remaining volume;
- attributable commissions and fees;
- broker signs preserved and each component counted once;
- no hypothetical future close costs;
- UNKNOWN when history, mapping, or attribution is incomplete or ambiguous.

No competing A11-era accounting formula remains normative in the inspected ADR/B1 summaries. A11 itself is retained unchanged.

## 4. F-01 ownership precedence

**Result: VERIFIED.**

The inspected ADR-002/A12 and B1 design require exclusive GoldScalper ownership per managed symbol on netting accounts. MIXED/UNKNOWN ownership blocks new exposure and pending fills, prohibits aggregate position close/modify/reverse, preserves broker-side protective orders, and requires flat-symbol recovery before exclusive ownership can be re-established. Hedging behavior remains unchanged.

F-01 MIXED/UNKNOWN ownership precedence is controlling over accounting-based DAILY_FLATTEN. An accounting result, including UNKNOWN, does not authorize modification of a potentially mixed aggregate netting position.

## 5. A11/A12 integrity and scope

The following unchanged blob SHAs were verified at the reviewed Head:

- A11: `c50525cd94cc9ce315148fece8c99fff5dcad1539813aa6c3d86f76aa773973d`
- A12: `235633255df3e5b2560d5cfceddcc21c41f2c3dbc09df2ef7465a1a36bbba27c`

The two remediation commit diffs contain no changes to Decision Register, Open Items, Implementation Roadmap, `tests/scenarios.md` (#32–#49), parameter inventory v0.1, CSV schema, or MQL5 source.

## 6. CI evidence

### Push CI — run #429

- Run ID: `51740552675`
- Exact SHA: `3f251457e65a2092868529883cf552113e849cdb41d53f2beda93e27f64081fe`
- Conclusion: SUCCESS
- Python syntax: PASS
- MQL5 include dependency lint: PASS (28 source files scanned)
- Documentation lint: PASS
- Automated tests: 89 passed

### Pull Request CI — run #430

- Run ID: `51740556475`
- Exact SHA: `3f251457e65a2092868529883cf552113e849cdb41d53f2beda93e27f64081fe`
- Conclusion: FAILURE
- Python syntax: PASS
- MQL5 include dependency lint: PASS
- Documentation lint: FAIL
- Tests: SKIPPED after documentation lint failure

The fetched job log identifies two immutable-audit-history violations against the historical report:

`goldscalper-ea/docs/audit/chat-technical-review-pr-8-f01-f02-a12-2026-12-25-4a785b8a07a4.md`

The linter reports that the audit/evidence file was changed after its first commit (references `7e85161b9028`, `c95dfb5c5944`, and `6eafe39500dc`) and instructs that corrections be added as a new dated file. The two remediation commits under review did not change that historical report. Nevertheless, PR CI #430 is a blocking failure and must be resolved through an append-only compliant process; do not rewrite the historical audit report or bypass the lint.

## 7. Governance and evidence limitations

At the time of review, PR #8 was reported Open / Ready for Review / Not Merged. The available PR review list contained COMMENTED submissions, not a formal APPROVED review for this exact Head. Branch protection and required-check configuration were not independently verified.

This documentation audit does not establish:
- MetaEditor compilation;
- MT5 runtime or netting transaction behavior;
- Strategy Tester F-01/F-02 validation;
- cross-broker runtime validation.

G-01 remains independently OPEN and continues to gate activation of the ATR-relative spread test.

## 8. Disposition table

| Item | Result |
|---|---|
| AUD-PR8-F01-F02-01 | VERIFIED / CLOSED |
| AUD-PR8-F01-F02-02 | VERIFIED / CLOSED |
| A11 immutability | PASS |
| A12 integrity | PASS |
| Whole-OP formula completeness | PASS |
| No competing normative accounting formula found | PASS |
| F-01 ownership precedence | PASS |
| Remediation scope control | PASS |
| Push CI #429 | PASS |
| Pull Request CI #430 | FAIL — BLOCKING |
| Formal exact-HEAD approval / branch rules | NOT VERIFIED |
| MT5 runtime validation | NOT TESTED |

## 9. Required follow-up

1. Build Chat must investigate and resolve the PR CI #430 immutable-audit-history lint failure without modifying historical audit evidence or bypassing lint.
2. Run both push and pull-request CI on the resulting exact Head; both must succeed.
3. Audit Chat should perform a narrow exact-SHA re-review of the CI remediation commit and verify no unauthorized scope changes.
4. Project Owner retains final acceptance and merge authority.
5. B1 implementation remains gated by PR #8 acceptance/merge and all independent prerequisites, including G-01 where applicable.

## 10. Audit authority boundary

This report is an append-only audit artifact. Audit Chat did not modify source code, strategy, parameters, ADR decisions, specifications, governance decisions, branch/PR metadata, or merge state. Finding dispositions above apply only to the exact reviewed snapshot stated at the top of this report.
