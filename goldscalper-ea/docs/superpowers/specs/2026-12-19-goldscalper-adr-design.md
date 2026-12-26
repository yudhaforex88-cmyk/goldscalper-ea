# GoldScalper EA — ADR Governance and Coding Design

**Status:** Approved — document structure and workflow only; not approval of strategy decisions or amendment contents  
**Date:** 2026-12-19  
**Repository:** `yudhaforex88-cmyk/goldscalper-ea`  
**Working branch:** `build/b0-foundation`  
**Audit basis:** Independent audit report for PR #3, HEAD `45ac0cb`

## 1. Purpose

Establish a controlled documentation and coding workflow for GoldScalper EA. Resolve specification conflicts before the affected implementation batches begin, preserve the strategy's approved intent, and keep the independent audit role separate from ADR/coding preparation.

The strategy's top-level flow remains:

`Market → Signal → Risk → Trade`

No strategy parameter, threshold, formula, session, risk rule, or trading behavior may be silently changed during technical remediation.

## 2. Source-of-truth policy

1. `docs/adr-002-alur-logika.md` is the single normative architecture and logic source.
2. Approved amendments are first recorded in individual amendment records, then incorporated into ADR-002 and its amendment history (§12).
3. Amendment records explain provenance, rationale, affected contracts, and acceptance tests. They do not become competing normative specifications after incorporation.
4. `decisions/strategy-decision-register.md` contains unresolved and proposed strategy decisions. An item becomes normative only after explicit owner approval and incorporation into ADR-002.
5. Coding, CSV, and roadmap documents are subordinate implementation specifications. If they conflict with ADR-002, ADR-002 governs and the discrepancy must be corrected before implementation.
6. Each audit finding retains its provenance label: `[V]` verified evidence, `[I]` inference, or `[U]` proposal requiring owner decision.

## 3. Approved document structure

All paths are relative to `goldscalper-ea/`.

```text
docs/
├── adr-002-alur-logika.md
├── amendments/
│   ├── ADR-002-A01-decision-ownership.md
│   ├── ADR-002-A02-zone-state-machine.md
│   ├── ADR-002-A03-basket-execution.md
│   ├── ADR-002-A04-risk-guard.md
│   ├── ADR-002-A05-hash-identity.md
│   └── ADR-002-A06-csv-schema.md
├── audit/
│   ├── independent-audit-handoff.md
│   └── independent-audit-report-2026-12-19.md
├── decisions/
│   └── strategy-decision-register.md
├── evaluation/
│   ├── csv-evaluation-protocol.md
│   ├── dataset-manifest-spec.md
│   └── trial-ledger-spec.md
├── coding/
│   ├── ADR-CODING-B0.md
│   ├── dependency-manifest.json
│   └── implementation-roadmap.md
├── governance/
│   └── adr-governance-and-repository-hygiene.md
└── superpowers/
    ├── specs/
    │   └── 2026-12-19-goldscalper-adr-design.md
    └── plans/
        └── 2026-12-19-goldscalper-adr-coding-plan.md
```

## 4. Amendment allocation

| Amendment | Audit findings | Scope |
|---|---|---|
| A01 — Decision ownership and signal contracts | L-01, L-02, L-10, L-11, L-12 | `SignalContext`, pure `TradePlanner`, separation of signal decisions from entry attempts, deterministic T5 timing, enum-to-CSV mapping, shared type contracts |
| A02 — Zone state machine | L-03, L-04, L-06 | Confirmation-window identity and cancellation, touch counting and semantics, unambiguous zone geometry and transitions |
| A03 — Basket execution | L-08, L-09, L-13 | Exit versus modify reasons, per-OP state, basket lifecycle and cooldown, pending/fill outcomes under spread, margin, and news conditions |
| A04 — Risk and guard ownership | L-05, L-07 | DD tier table and hysteresis, one guard snapshot/evaluator, Friday entry block versus broker-close flatten, guard effects on entry/pending/exit |
| A05 — Hash identity and provenance | AR-06, BC-01..BC-04, CV-04 | param_hash/constants_hash/logic_hash/run_fingerprint/compatibility_key/run_key separation |
| A06 — CSV schema and provenance | AR-04/05/06, CV-01..CV-05, CV-08/09 | signals vs entry_attempts, counterfactual event family, split/run manifests and schema major proposal |
| Governance | L-14, GV-01..GV-08 | ADR status/history, evidence labels, old-document banners, branch/issue workflow and archive inventory |

These allocations are organizational. Every finding must be checked against the actual source and related findings before acceptance. No finding is accepted solely because it appears in the audit report.

## 5. Decision register

G-01 through G-30 remain open until explicitly decided by the strategy owner. The register must include for each item: exact question, affected batches, evidence/source, proposed alternatives if any, decision owner, status, approval date, and ADR-002 incorporation reference.

Open items include ATR timeframe/period; day rollover timezone; zone geometry; TP1/TP2/TP3, BE and R definitions; M30 score components/weights; session/spread/margin thresholds; request hash and OP1 deviation policy; `tolerance_used`; equity peak treatment of deposits/withdrawals; zone-rank lifecycle; INVALID-zone lock semantics; and whether evaluation trade count means OP or basket.

No numeric values or formulas may be invented to close these items.

## 6. CSV evaluation workstream

The evaluation documents cover O-01 through O-14 and the proposed additions to CSV schemas. They must preserve the separation between EA telemetry and Python evaluation:

- MT5 Strategy Tester produces raw observations.
- EA logs facts and decisions; logging must not alter trading state.
- Python validates, joins, labels, evaluates, and records experiment provenance; it must not fabricate unrecorded EA decisions.
- Signals rejected before entry and later entry attempts must remain distinguishable.
- Counterfactual outcomes are required before T2 selection relies on rejected/low-score signal re-evaluation; their complete horizon/price/exit/censoring and eligibility conventions remain OPEN under G-23.
- Trial accounting must include discarded attempts, not only ingested or winning candidates.
- Holdout split and selection criteria must be frozen before tuning; holdout is used once for the sealed final candidate.
- One A05 compatibility-key definition, tester model, history source, spread assumptions, account settings, and news-calendar provenance must be explicit. No separate research-risk mode is assumed without an approved decision G-24.
- Any threshold or statistical acceptance number not already approved remains an owner decision, not an implementation default.

The proposed `trial_ledger`, `split_manifest.json`, dataset manifest, and schema changes remain proposals until incorporated into approved specs.

## 7. Coding B0 workstream

`ADR-CODING-B0.md` defines implementation-only remediation for D-01 through D-09 and the B0 acceptance gates. It must not modify strategy behavior.

Required concerns include production MQL5/Python hash parity; hash precision and identity separation; constants coverage; CSV concurrency, sanitization and lifecycle; dependency lint matching ADR-002 §3.1; UTF-16 MT5 `.set` input; single version source; documentation cleanup; and repository hygiene.

MetaEditor MT5 compilation is verified by the user in the MT5 environment. No compile success may be claimed without direct compile evidence. CI, lint, Python tests, and MT5 compile are distinct checks.

## 8. Workflow and approval gates

1. Verify audit findings against repository code and documents.
2. Draft A01–A04 and governance changes.
3. Record unresolved strategy decisions without guessing.
4. Draft CSV evaluation specifications.
5. Draft ADR-CODING-B0 and implementation roadmap.
6. Reconcile all subordinate documents against ADR-002.
7. Run documentation consistency checks and request independent audit.
8. Incorporate verified audit feedback; obtain owner approval for strategy decisions.
9. Only then create a separate implementation plan for code changes and request approval before coding.

The independent AI team performs the audit. The assistant prepares ADR/coding documents, evaluates supplied findings against repository evidence, and does not replace the independent audit.

## 9. Explicit non-goals

- No MQL5 strategy implementation in this documentation-design phase.
- No silent strategy tuning or parameter selection.
- No merging PR #3 or declaring B0 complete.
- No claim that MetaEditor compilation has passed.
- No holdout inspection or optimization work.

## 10. Acceptance criteria for this design

- ADR-002 is explicitly identified as the only normative source.
- Every L finding is allocated to a reviewable amendment or governance record.
- Every G item remains visibly unresolved until owner approval.
- Every O item is mapped to an evaluation specification or a documented disposition.
- D-01 through D-09 are mapped to B0 coding tasks and verification gates.
- No conflicting duplicate source-of-truth documents are introduced.
- The independent audit remains separate from coding. The current independent report is a documentation audit and does not certify MetaEditor compilation, MT5 runtime parity or B0 gates.
