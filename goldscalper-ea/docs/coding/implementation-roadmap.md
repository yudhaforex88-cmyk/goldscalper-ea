# GoldScalper Implementation Roadmap

**Status:** Proposed execution ordering; no code changes authorized by this document alone.  
**Normative source:** ADR-002.  
**Decision prerequisites:** Individual G-01 through G-30 statuses follow the decision register. G-22 identity and numeric canonicalization are approved and incorporated; unrelated G decisions remain OPEN unless separately approved.

## Current Owner-approved execution priority — 2026-12-28

This local-first execution overlay sets the immediate delivery priority. It does not rewrite ADR-002 batch dependencies, approve OPEN strategy decisions, change parameter ranges/steps, or authorize code changes by itself. Each bounded change package must first receive explicit Project Owner approval in chat.

### Initial local sequence

1. **Repository and runtime baseline:** inspect exact source/branch/HEAD, current compile state, MT5 link target, existing test scripts, parameter inventory, CSV writer/schema, and current CI evidence.
2. **Minimum runnable EA:** identify the smallest approved implementation slice needed to compile and run in local MetaEditor/MT5. Preserve all approved behavior; do not fill missing strategy rules with inferred defaults.
3. **Strategy Tester smoke test:** establish that the EA initializes, executes a bounded test, and emits expected logs/files. Label this as smoke-test evidence only.
4. **CSV verification:** validate actual emitted G0 CSV against existing schema 1.1 and GS-PARAM-HASH-V2. Do not change schema, hash membership, canonicalization, parameter defaults, ranges, or steps in this stage.
5. **Offline CSV analysis:** use local Python to validate and compare runs and prepare candidate `.set` files from the already permitted parameter space. No server or Debian/OCI infrastructure is required for this local workflow.
6. **Candidate retest:** run candidates through MT5 Strategy Tester and preserve exact input, data interval, tester settings, source identity, and result provenance.
7. **Later validation:** apply ADR-002 and the evaluation protocol for walk-forward, holdout, stress, and forward/demo evidence before any final candidate or deployment claim.

### Deferred infrastructure

Debian trust bootstrap, OCI/package acquisition, controlled Debian toolchain, timezone dataset generation, production TZif loader, production Trusted UTC provider/transport, and server/deployment automation are deferred from this initial objective. Existing approvals and normative requirements remain in force. Deferral is not cancellation and does not authorize a substitute such as unvalidated broker time or hard-coded timezone/session rules.

If an approved strategy requirement cannot be tested without one of these deferred dependencies, stop at that dependency, explain the blocker and propose the smallest bounded Owner decision. Do not bypass the dependency.

### Immediate next gate

Complete the read-only baseline inspection and present a minimum runnable EA plan with affected files, prerequisites, risks, tests, and explicit exclusions. Wait for Owner approval before editing source or test files.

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

Prerequisites: G-02 rollover/timezone/DST; G-06 session and spread/margin units; G-21 broker Friday close source, offset status and pending-cancel/daily-flatten basis.

## B2 — Pivot

Prerequisites: G-01 ATR policy, confirmed PivotFractal parameters/version, no-repaint contract, source-buffer contract and fixture data.

## B3 — Zone and mode

Prerequisites: G-01 ATR policy; G-03 zone geometry; G-10 zone retention/counter lifecycle; G-11 INVALID lock; G-16 orientation/direction/ranking; G-17 pivot-bar touch. A02 must be accepted with every state/orientation/close-class cell resolved and tests.

## B4 — Signal

Prerequisites: G-01 ATR policy; G-04 initial plan/RR formulas; G-05 score components/weights; G-14 confirmation-window count; G-15 T5 retry/plan refresh/gap behavior; G-18 numerical M5 patterns; G-23 counterfactual convention if T2 selection uses it; G-28 log_floor boundary; G-29 MinRR owner/stage. A01 and the relevant A06 schema must be approved.

## B5 — Filters and risk

Prerequisites: G-02 rollover; G-06 session/spread/margin; G-07 request hash and OP1 deviation; G-09 peak/day-start cash-flow policy; G-13 DD thresholds/hysteresis; G-21 Friday and daily flatten basis; G-24 only if a separate research-risk mode is approved.

## B6 — Basket execution

Prerequisites: G-04 TP/BE/R; G-07 request hash/deviation; G-15 retry/plan refresh; G-19 terminal basket/pending/cooldown behavior; G-20 spread/margin/broker retry and partial fills; G-21 Friday flatten/pending behavior; G-30 shared formula and live state ownership. A03 must define every terminal event and per-OP transition.

## B7 — Python pipeline

Prerequisites: G-08 tolerance_used; G-12 evaluation unit; G-22 identity hierarchy; G-23 counterfactual convention; G-26 frozen split/embargo/state policy; approved schema major and manifest/ledger versions. Do not freeze CSV schema while these remain unresolved.

## B8 — Optimization and forward validation

Prerequisites: G-25 inferential/stability/stress/regime policy; G-26 split/embargo/holdout process; G-27 optimizer pass accounting; all prior decisions incorporated; data quality review passed; analysis plan pre-registered; final holdout untouched.

## Cross-batch controls

- A batch cannot start until all listed prerequisites are approved and testable.
- Any strategy behavior change requires an ADR-002 amendment before code changes.
- The independent audit's proposals remain [U] until approved.
- Development/acceptance runs exclude the sealed final holdout.
- One issue and one branch per batch; branch naming must follow CONTRIBUTING.
- Each batch has explicit acceptance tests, independent review and reproducible evidence.
- Passing a backtest or optimization does not automatically authorize live deployment.
