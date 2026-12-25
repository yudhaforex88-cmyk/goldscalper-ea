# GoldScalper Implementation Roadmap

**Status:** Proposed execution ordering; no code changes authorized by this document alone.  
**Normative source:** ADR-002.  
**Decision prerequisites:** Individual G-01 through G-30 statuses follow the decision register. G-22 identity and numeric canonicalization are approved and incorporated; unrelated G decisions remain OPEN unless separately approved.

## B0 — Foundation remediation

Prerequisites: G-22 hash identity/precision decision approved and incorporated through A05/A07; ADR-CODING-B0 and the G-22 implementation plan approved; current code audit D-01..D-09 incorporated into implementation tasks.

Work packages:
1. Canonical hash identity and precision policy.
2. Constants classification, provisional status and complete manifest mechanism.
3. MQL5/Python parity using five genuine MT5-exported .set fixtures and one shared vector source.
4. CSV writer reliability, concurrency, failure-path recording and passive G0 provenance.
5. Machine-readable dependency manifest and complete include lint.
6. UTF-16 LE .set parser and fixtures.
7. Single-source versioning, changelog and documentation checks.
8. CI checkout/test workflow for repository object format.
9. Archive/duplicate directory inventory; no deletion until owner disposition.
10. Local MetaEditor compile and parity evidence in user's MT5 environment.

Exit gates are exactly those in ADR-CODING-B0 §9. Do not mark B0 complete based on CI alone.

## B1 — Account and time

B1 acceptance must exercise at least two distinct validated broker profiles as a mandatory minimum (not optional), historical time/DST replay, logical-symbol alias/suffix mapping, differing symbol/account specifications, session/holiday exceptions, unknown/stale/conflicting profile paths, and deterministic replay. Include fixed-offset and DST-changing policy profiles when both types are within the supported broker scope. A broker profile is data/configuration; it must not create a strategy-specific code branch.

Prerequisites: ARCH-01/A08 cross-broker portability, ARCH-02/F-01 netting ownership, G-02 UTC trading-day boundary, G-06 session/spread/margin policy, and G-21 weekly-break/DAILY_LOCK policy are APPROVED AND INCORPORATED through A08/A09/A10/A11/A12. A11 remains the historical record for its 2026-12-24 approvals; A12 adds exclusive symbol ownership for netting accounts and whole-OP lifecycle P/L reconstruction for DAILY_FLATTEN. B1 design must implement account-margin-mode validation, stable position/deal ownership continuity, external-transaction monitoring, fail-closed MIXED/UNKNOWN handling, preservation of broker-side protection, explicit OP-to-position mapping, and single-count accounting of realized/remaining P/L, swap, commissions and fees. Start `build/b1-account-clock` only after Audit Chat has reviewed the exact documentation HEAD, the Project Owner has accepted/merged PR #8, and the implementation plan is reconciled to the final ADR/spec. Exness-only smoke testing is insufficient.

## B2 — Pivot

Prerequisites: G-01 ATR policy, confirmed PivotFractal parameters/version, no-repaint contract, source-buffer contract and fixture data.

## B3 — Zone and mode

Prerequisites: G-01 ATR policy; G-03 zone geometry; G-10 zone retention/counter lifecycle; G-11 INVALID lock; G-16 orientation/direction/ranking; G-17 pivot-bar touch. A02 must be accepted with every state/orientation/close-class cell resolved and tests.

## B4 — Signal

Prerequisites: G-01 ATR policy; G-04 initial plan/RR formulas; G-05 score components/weights; G-14 confirmation-window count; G-15 T5 retry/plan refresh/gap behavior; G-18 numerical M5 patterns; G-23 counterfactual convention if T2 selection uses it; G-28 log_floor boundary; G-29 MinRR owner/stage. A01 and the relevant A06 schema must be approved.

## B5 — Filters and risk

Prerequisites: G-02 rollover, G-06 session/spread/margin policy, and G-21 Friday/daily flatten basis (approved/incorporated); G-07 request hash and OP1 deviation; G-09 peak/day-start cash-flow policy; G-13 DD thresholds/hysteresis; G-24 only if a separate research-risk mode is approved.

## B6 — Basket execution

Prerequisites: G-04 TP/BE/R; G-07 request hash/deviation; G-15 retry/plan refresh; G-19 terminal basket/pending/cooldown behavior; G-20 spread/margin/broker retry and partial fills; G-21 Friday flatten/pending behavior (approved/incorporated); G-30 shared formula and live state ownership. A03 must define every terminal event and per-OP transition.

## B7 — Python pipeline

Prerequisites: G-08 tolerance_used; G-12 evaluation unit; G-22 identity hierarchy; G-23 counterfactual convention; G-26 frozen split/embargo/state policy; approved schema major and manifest/ledger versions. Do not freeze CSV schema while these remain unresolved.

## B8 — Optimization and forward validation

Prerequisites: G-25 inferential/stability/stress/regime policy; G-26 split/embargo/holdout process; G-27 optimizer pass accounting; all prior decisions incorporated; data quality review passed; analysis plan pre-registered; final holdout untouched.

## Cross-batch controls

- A batch cannot start until all listed prerequisites are approved and testable.
- Any strategy behavior change requires an ADR-002 amendment before code changes.
- Audit Chat reviews the exact documentation/source HEAD; unapproved audit proposals remain [U] until accepted by the Project Owner.
- Development/acceptance runs exclude the sealed final holdout.
- One issue and one branch per batch; branch naming must follow CONTRIBUTING.
- Each batch has explicit acceptance tests, exact-SHA Audit Chat review and reproducible evidence.
- Passing a backtest or optimization does not automatically authorize live deployment.
