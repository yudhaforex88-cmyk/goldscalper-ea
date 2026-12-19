# Remediation Register — Independent Audit 2026-12-19

**Audit report:** `independent-audit-report-2026-12-19.md`  
**Audited HEAD:** `21cd7bd0ad25a77263de25783c392b94fe978e91e0ba99998fb4c94b955a4eab`  
**Remediation branch:** `build/b0-foundation`  
**Current status:** Documentation remediation drafted; independent re-audit and B0 execution evidence still required.

## Status definitions

- **DOC-DRAFT:** a documentation proposal or corrective control was added; not accepted as normative and not closed.
- **PARTIAL:** a portion of the finding is addressed in documentation, but an owner decision, test, implementation or independent verification remains.
- **BLOCKED-OWNER:** a strategy/engineering owner decision must be made before implementation or closure.
- **NOT-VERIFIED:** requires external execution evidence (e.g. MetaEditor, current CI, genuine MT5 exports, archive inventory).
- **RE-AUDIT:** the reviewer must re-check the current branch state; a document edit alone is not closure.

No finding is marked CLOSED by this register. All [U] proposals remain proposals.

## A. Architecture and ADR

| Finding | Severity / block | Remediation document | Current disposition | Remaining requirement |
|---|---|---|---|---|
| AR-01 | High / B4 | A01 §2.1; G-29 | DOC-DRAFT | Owner must confirm MinRR remains a signal-stage eligibility check or explicitly choose another stage |
| AR-02 | High / B4, B6 | A01 §2.2; G-30 | DOC-DRAFT | Owner approves shared formula contract; define TradeMath API and ExitManager live-value ownership |
| AR-03 | Medium / B0, B4 | A01 §3; dependency-manifest.json | PARTIAL | Place TradePlanner/SignalContextBuilder in approved architecture; machine manifest must match after approval |
| AR-04 | Medium / B4/B6/B7 | A01 §4.2; A06 §2.2 | PARTIAL | G-15/G-20 retry semantics; schema and per-OP recording tests |
| AR-05 | Medium / B4 | A01 §6; A06 §3 | PARTIAL | Complete final enum/token inventory and versioned reason taxonomy; owner approval for new tokens |
| AR-06 | High / B0, B7 | A05/A06; ADR-002 §13 | DOC-DRAFT | G-22 and owner approval before ADR §8.4/§7 changes are incorporated |

## B. Temporal and state machine

| Finding | Severity / block | Remediation document | Current disposition | Remaining requirement |
|---|---|---|---|---|
| TS-01 | High / B4 | A02 §2; G-14 | BLOCKED-OWNER | Select exact M5 count-1 convention and timestamped examples |
| TS-02 | High / B3 | A02 §4–5; G-16 | BLOCKED-OWNER | Resolve every OPEN directional transition cell; verify Bounce cannot be invalidated by an ambiguous origin-side interpretation |
| TS-03 | High / B6 | A03 §4–5; G-19 | BLOCKED-OWNER | Decide pending outcomes on SL/full TP/BE/flatten and terminal basket state |
| TS-04 | Medium / B6 | A03 §3; G-20 | PARTIAL | Approve broker partial-fill/partial-close and rejection/retry behavior; test volume reconciliation |
| TS-05 | Medium / B4/B6 | A01 §5; G-15 | BLOCKED-OWNER | Decide T5 retry, plan/RR refresh and session/weekend gap behavior |
| TS-06 | Medium / B5/B6 | A03 §6–7; G-19/G-20 | BLOCKED-OWNER | Decide spread/margin defer vs terminal skip, cooldown start event and retry policy |
| TS-07 | Medium / B5 | A04 §4; G-21 | BLOCKED-OWNER | Decide pending cancellation time Friday, offset status, broker close source and losing-OP P/L basis |
| TS-08 | Medium / B3/B4 | A02 §6; G-16 | BLOCKED-OWNER | Decide distance metric/reference price/tie-breakers for top-four and nearest-zone selection |

## C. Risk and strategy decisions

| Finding | Severity / block | Remediation document | Current disposition | Remaining requirement |
|---|---|---|---|---|
| RS-01 | High / B5 | G-13; ADR-002 §6 note; A04 §1 | BLOCKED-OWNER | Approve DD tier boundaries, comparison operators and hysteresis; current 1% text is not treated as finalized |
| RS-02 | High / B1–B8 | Register G-13..G-30; roadmap | PARTIAL | Owner must resolve applicable OPEN records before each batch; no defaults |
| RS-03 | Medium / B5 | G-09 | DOC-DRAFT | Owner decides cashflow treatment for lifetime peak and day-start equity/DAILY_LOCK boundaries |
| RS-04 | High / B4/B5/B7 | implementation-roadmap.md | PARTIAL | Re-audit prerequisites; G-04/G-01/G-08/G-12 and G-13..G-30 remain open as mapped |
| RS-05 | Medium / — | strategy-decision-register.md | DOC-DRAFT | Register fields now include owner/date/incorporation/alternatives; verify against full decision-register spec |

## D. CSV, dataset and anti-overfitting

| Finding | Severity / block | Remediation document | Current disposition | Remaining requirement |
|---|---|---|---|---|
| CV-01 | High / B4/B7 | evaluation protocol §3; A06 §2.3; G-23 | BLOCKED-OWNER | Approve horizon, price side, hypothetical entry/exit, R, censoring, computation owner and eligibility aggregation |
| CV-02 | High / B7 | dataset manifest §§2–3; A06 §2.6 | DOC-DRAFT | Re-audit two-phase pre-run inventory/split and post-run dataset manifest |
| CV-03 | High / B3–B8 | evaluation protocol §4; manifest §5; A06 §4 | PARTIAL | Freeze absolute holdout dates and enforce development/acceptance exclusion; G-26 remains OPEN |
| CV-04 | Medium / B7 | A05 §2–3; evaluation protocol §7 | DOC-DRAFT | Approve the canonical identity hierarchy and compatibility dimensions under G-22 |
| CV-05 | Medium / B7 | dataset manifest §3 | DOC-DRAFT | Re-audit dataset header versus per-run identity fields after implementation |
| CV-06 | High / B5/B7/B8 | evaluation protocol §6; G-24 | DOC-DRAFT | No separate research-risk mode is assumed; owner must decide if one is required |
| CV-07 | Medium / B8 | trial ledger §3; G-27 | PARTIAL | Prove MT5 generated passes can be enumerated and preserved; otherwise no final selection using optimizer passes |
| CV-08 | Medium / B7 | A06 §§1–3; G-23 | DOC-DRAFT | Approve exact column/type schema and major-version migration before altering csv-schema |
| CV-09 | Low / — | evaluation protocol §9 | PARTIAL | Implement differential test proving full/minimal telemetry produces identical decision sequences |

## E. B0 coding contract and build readiness

| Finding | Severity / block | Remediation document | Current disposition | Remaining requirement |
|---|---|---|---|---|
| BC-01 | High / B0 | ADR-CODING-B0 §2.2; G-22 | BLOCKED-OWNER | Approve per-parameter scaled-integer precision and input rejection policy; no exact original text from input double |
| BC-02 | High / B0/O-06 | ADR-CODING-B0 §2.3; A04; G-13/G-22 | BLOCKED-OWNER | Approve provisional-hash gate semantics; classify every GS_* constant; no provisional data in selection |
| BC-03 | Medium / B0 | ADR-CODING-B0 §2.4; A05 | PARTIAL | Define exact logic-manifest files, serialization and CI enforcement under G-22 |
| BC-04 | Medium / B0/B7 | A05; ADR-CODING-B0 §2.1 | DOC-DRAFT | A05 conflicts with current ADR §8.4 by proposal; only owner-approved ADR amendment can resolve this |
| BC-05 | Medium / B0 | ADR-CODING-B0 §3 | PARTIAL | Implement and run concurrency, INIT_FAILED, OnDeinit reason, writer-error and schema tests |
| BC-06 | Medium / B0/B4 | dependency-manifest.json; ADR-CODING-B0 §4 | PARTIAL | Approve dependency manifest against A01/ADR; update lint and verify source roots in code |
| BC-07 | Medium / B0 | ADR-CODING-B0 §5; G-22 | NOT-VERIFIED | User/MT5 environment must provide five genuine exported .set files; same fixtures must be consumed by Python and MQL5 |
| BC-08 | Medium / B0 | ADR-CODING-B0 §6–7; README/param-hash/CHANGELOG fixes | PARTIAL | Implement version-consistency/docs lint tests; verify CI checkout on exact PR SHA-256-object repository |
| BC-09 | Medium / B0 closure | ADR-CODING-B0 §8 | DOC-DRAFT | Create evidence files in docs/audit/evidence after actual MT5 compile/parity/CI/lint runs |

### B0 gate status (still not verified)

| Gate | Status |
|---|---|
| MetaEditor compile | NOT VERIFIED |
| Current-HEAD include lint | NOT VERIFIED |
| Five-case production MQL5/Python parity with genuine MT5 .set exports | NOT VERIFIED |
| CI green on exact current PR head | NOT VERIFIED (latest observed run was pending at the time of this register) |
| ZIP/duplicate-directory hygiene disposition | NOT VERIFIED; no deletion authorized |

## F. Governance and repository hygiene

| Finding | Severity / block | Remediation document | Current disposition | Remaining requirement |
|---|---|---|---|---|
| GV-01 | Medium / — | governance register §1; ADR-002 §13 | DOC-DRAFT | Verify L-14 traceability and audit approval of governance policy |
| GV-02 | Medium / — | A01–A06 evidence labels; governance §2 | PARTIAL | Re-audit all claim/proposal labels across new docs |
| GV-03 | Medium / — | design spec status; governance §3 | DOC-DRAFT | Confirm owner and scope statement for design structure approval; align status vocabulary everywhere |
| GV-04 | Medium / A01/A02 | A01/A02 DRAFT banners; plan status | PARTIAL | A01/A02 not ready for owner acceptance until open dependencies are resolved |
| GV-05 | Low / — | implementation plan tracking and execution record | PARTIAL | Re-audit checklist accuracy and all repository paths; no false claim of full consistency review |
| GV-06 | Medium / implementation use | banners in architecture/state-machine/csv-schema/parameters/roadmap | DOC-DRAFT | Keep summaries synchronized after owner-approved incorporation |
| GV-07 | Medium / B0 closure | governance register §5 | NOT-VERIFIED | Full archive listing/diff/hash and owner-approved disposition required before deletion/relocation |
| GV-08 | Medium / PR merge | PR #3 body updated | DOC-DRAFT | Verify PR body and preserve Issue #2 as open until B0 gates pass |

## Re-audit rule

The independent reviewer must use the latest branch head and record that SHA. A finding becomes CLOSED only after the correction is present, the required owner decision (if any) is incorporated, and the relevant test/evidence is independently verified. This register does not grant implementation approval and does not change any trading strategy rule.
