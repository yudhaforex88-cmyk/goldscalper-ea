# GoldScalper — Decision & Progress Checkpoint

**Checkpoint date:** 2026-12-18  
**Repository:** yudhaforex88-cmyk/goldscalper-ea  
**Checkpoint purpose:** Preserve confirmed decisions, reported development status, and verified GitHub state.

---

## 1. Confirmed decisions

### D-001 — Formal re-entry rule
- Re-entry must be governed by a formal, explicit rule rather than conflicting or informal descriptions.
- The prior discussion referenced these candidate/source-derived limits: wait 6 closed M5 candles after a basket closes; maximum 2 baskets per zone per day; maximum 4 baskets per day.
- **Important status:** Those numeric limits were previously interpreted from `parameters.md`; they are not independently re-verified against the current GitHub repository in this checkpoint. Treat the numeric details as pending source-of-truth audit until the authoritative document is present and reconciled with `open-items.md`.

### D-002 — Drawdown above 10%
- When drawdown exceeds 10%, reduce risk to 25%.
- Stop opening new trades for one day (operationally interpreted as a 24-hour cooldown from trigger).
- During cooldown, existing positions may continue to be managed by the protective/exit logic; no new entries.
- Do not infer an automatic risk-tier release threshold (for example, 9%) unless separately approved.

### D-003 — Broker server-time detection and offset
- Detect broker server time and adjust the server-to-GMT offset dynamically in live operation.
- Strategy Tester requires an explicit historical/server-offset configuration where tester time mapping cannot provide reliable live-equivalent offset detection.
- Time/session calculations must use the detected/configured offset consistently; do not hard-code a universal broker offset.

---

## 2. Development workflow — locked

Use **Batch-Based Development & Synchronization** for all future work:

1. Inspect the exact source baseline and module contracts.
2. Perform direct and indirect dependency impact analysis.
3. Change only the necessary functions/modules; preserve unaffected code.
4. Synchronize interfaces, structures, parameters, documentation, and callers.
5. Verify with unit, integration, regression tests, and MetaEditor compilation as applicable.
6. Record the evidence, commit, and update the decision log.

Change-scope rules:
- Function change → edit that function.
- Module change → edit that module.
- Interface change → synchronize all callers.
- Data-structure change → audit all consumers.
- Strategy-rule change → audit the complete decision flow.
- Core change → audit all dependents.
- Full rewrite only with a documented architectural reason and impact analysis.

A batch is not complete merely because one file compiles. Record baseline, changed files, dependency impact, test results, compiler results, commit SHA, and decision-log changes. Do not proceed to the next batch until the current batch has been validated.

---

## 3. Last reported development status

The following is the status reported in the development conversation; it is not a claim that all corresponding source files are currently committed to this repository.

| Batch | Scope | Last reported status |
|---|---|---|
| B001 | Core, Account, Clock | MetaEditor compile reported by user: 0 errors, 0 warnings. Version format corrected to `1.12`. |
| B002 | PivotFractal, PivotReader | PivotFractal and EA compile reported by user: 0 errors, 0 warnings. Confirmed pivots are intended to use closed right-bars to avoid repainting. |
| B003 | ZoneEngine, ModeSwitch | Development/logic review in progress. User requested a state-machine sanity check before compiling; clarification was discussed and user authorized continuation. B003 must still undergo source-level audit and validation before being marked complete. |
| B004 | ScoreM30, PatternM5, SignalBuilder | Not yet started/validated in the reported sequence. |
| B005 | Spread, Session, News Filter | Not yet started/validated in the reported sequence. |
| B006 | EquityGuard, LotCalculator, RiskGate | Not yet started/validated in the reported sequence. |
| B007 | OrderExecutor, BasketManager, ExitManager | Not yet started/validated in the reported sequence. |
| B008 | CSV Logger, Python Optimization | Not yet started/validated in the reported sequence. |
| B009 | Integration, Strategy Tester, final validation | Not yet started. No live trading before B009 validation. |

### B003 cautions
- Re-open the exact source and documentation before changing or approving state transitions.
- Do not silently treat proposed parameters as locked: zone half-width 0.10 ATR, break buffer 0.15 ATR, 12-bar invalid lock, max 4 active zones, and third-touch invalidation remain proposals unless confirmed in the authoritative decision log.
- The previously discussed state flow must be checked against actual code and docs, not accepted from a diagram alone.
- Compile only after static review, dependency audit, and targeted tests.

---

## 4. Verified GitHub repository state at checkpoint creation

- Default branch: `main`
- Main HEAD at inspection: `e0566c663de9c2675850b59a197216cd5a52490227bfb4574c8dbd46e11a5901`
- Main tree contained one file: `goldscalper-ea.zip` (119,154 bytes).
- The B001/B002/B003 source files, decision log, test evidence, and claimed intermediate development commits were **not visible as separate files/commits on the inspected main branch**.
- Therefore, compile results above are recorded as user-reported evidence from the conversation, not independently reproduced from the current GitHub source tree.

---

## 5. Next required actions

1. Reconcile the current source package and authoritative documents with this checkpoint; specifically resolve the re-entry numeric limits against `parameters.md` and `open-items.md`.
2. Ensure the actual B001/B002 source and evidence are committed to Git before treating them as reproducible repository baselines.
3. Perform B003 source-level state-machine and dependency audit; then run targeted tests and MetaEditor compile.
4. Record B003 validation evidence and commit SHA before starting B004.
5. Keep live trading disabled until B009 integration and Strategy Tester validation are complete.

---

## 6. Status vocabulary

- **Reported:** stated in the development conversation, not independently verified from the current repository.
- **Git-verified:** directly observed in the inspected GitHub branch/tree.
- **Pending validation:** implementation or decision requires source inspection, tests, or compilation before it can be marked complete.
