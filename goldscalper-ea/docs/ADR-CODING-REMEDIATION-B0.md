# ADR-CODING-REMEDIATION-B0
## B0 Foundation — Coding Remediation Plan

| Metadata | Value |
|---|---|
| ADR ID | ADR-CODING-REMEDIATION-B0 |
| Version | 0.1 |
| Status | APPROVED — 2026-12-20 |
| Baseline | `c1be19adc667eb461a51420349300192e407cfbeadbe43086b73b0fbb5d5a990` |
| Branch | `build/b0-foundation` |
| Audit basis | GoldScalper EA Audit Report, 2026-12-20 |
| Scope | B0 coding and build-readiness remediation |

## 1. Purpose

This ADR defines the remediation plan for audit findings GS-01 through GS-16. It separates mechanical fixes from changes requiring Project Owner decisions and MT5 validation.

The plan does not authorize changes to trading strategy, strategy parameters, or deferred `SKELETON` modules.

## 2. Governing constraints

- Existing LOCKED ADR decisions remain authoritative.
- G-22 is authoritative for hash identity.
- `param_hash` represents exactly the 11 optimized inputs.
- `constants_hash` represents the behavior-affecting constants manifest.
- `logic_hash` represents a versioned strategy/logic manifest.
- `run_fingerprint` identifies the exact configuration and build.
- `compatibility_key` represents pooling compatibility dimensions.
- `run_key` identifies one execution.
- Numeric canonicalization uses per-parameter scaled integers after Owner approval.
- Excess precision must be rejected; silent rounding is prohibited.
- Telemetry remediation must remain passive and must not affect trading decisions.
- No archive is moved or deleted without Owner approval.
- MetaEditor/MT5 results must not be claimed without actual evidence.

## 3. Work packages

### WP-01 — CI diagnosis and recovery
**Findings:** GS-01 · **Priority:** P0

1. Retrieve full logs for CI run #131.
2. Identify the first failing job/step.
3. Distinguish checkout, environment, dependency, lint, and pytest failures.
4. Verify any suspected SHA-256 Git object-format issue from logs before changing checkout policy.
5. Fix only the confirmed cause and rerun CI.
6. Record the run URL and job results.

**Acceptance:** CI passes on the exact remediation commit; checkout uses the intended repository/revision; lint and pytest are confirmed to execute.

### WP-02 — Hash identity migration
**Findings:** GS-02, GS-03, GS-04 · **Priority:** P0 after Owner decisions

1. Define the exact 11 optimized inputs and canonical order.
2. Define per-parameter numeric scales and tolerance.
3. Implement scaled-integer canonicalization and reject excess precision.
4. Validate approved parameter ranges.
5. Separate `param_hash`, `constants_hash`, `logic_hash`, `run_fingerprint`, `compatibility_key`, and `run_key`.
6. Replace `CONST_V1` test placeholder with the actual runtime constants hash.
7. Create new Python/MQL5 golden vectors and prove parity.

**Acceptance:** `param_hash` contains only 11 optimized inputs; no silent rounding; out-of-range and excess-precision inputs are rejected; Python and MQL5 produce identical hashes using actual constants hash.

**Hold point:** Do not implement migration until Owner approves numeric scales, tolerance, excess-precision policy, and canonical serialization format. Legacy B0 hashes must not be mixed with the new format for candidate selection.

### WP-03 — .set reader and input validation
**Findings:** GS-05, GS-06, GS-07 · **Priority:** P1

1. Support UTF-8, UTF-8 BOM, and UTF-16 LE BOM.
2. Return explicit errors for unsupported encodings.
3. Detect duplicate keys, including alias/canonical collisions; do not use silent last-wins behavior.
4. Detect and report unknown keys.
5. Continue rejecting missing required optimized inputs.
6. Enforce step alignment only when generating or validating an optimizer grid. Do not apply optimizer step constraints as a universal validation rule to every input .set file, and do not round off-grid values.
7. Use five actual MT5-exported .set fixtures supplied by Owner.

**Acceptance:** supported encodings parse; duplicate/alias collisions are detected; unknown assignment keys are rejected except for the two recognized provenance inputs; missing required keys are rejected; optimizer-grid generation/validation enforces the declared step; general .set parsing does not reject values solely for being off-grid and does not round them; fixtures are genuine MT5 exports.

**Hold point:** DEC-04 (optimizer-grid-only step validation), DEC-05 (duplicate optimized keys), and DEC-06 (unknown assignment keys) are resolved by Owner decisions dated 2026-12-21. Five genuine MT5-exported fixtures are still required.

### WP-04 — Include lint and dependency coverage
**Finding:** GS-09 · **Priority:** P1

1. Add `Scripts/` to lint source roots.
2. Ensure every current `.mq5` and `.mqh` file is scanned.
3. Distinguish standard MQL5 includes from project includes.
4. Preserve failure for unresolved project includes.
5. Integrate a dependency manifest only after A01 is approved.

**Acceptance:** all source roots are covered, standard includes are classified correctly, and CI runs the same lint checks as local validation.

### WP-05 — Constants and logic manifest integrity
**Finding:** GS-08 · **Priority:** P1

1. Add automated macro-to-manifest verification.
2. Classify `GS_*` macros as behavior-affecting, telemetry-only, or build/version metadata.
3. Define logic manifest structure and versioning after Owner approval.
4. Mark constants hash PROVISIONAL until manifest membership is approved.
5. Resolve the status of `log_floor` against OPEN item G-28 before treating it as a final behavior constant.

**Acceptance:** mapping tests detect manifest drift; manifest membership and logic versioning are explicit; provisional/final status is documented.

### WP-06 — Version consistency and changelog
**Finding:** GS-10 · **Priority:** P2

1. Define one authoritative project version source.
2. Document mapping to MQL5 `#property version` format.
3. Add tests for version consistency across EA, constants, and Python tooling.
4. Add a CHANGELOG entry for changes actually implemented in B0.

**Owner decision recorded 2026-12-21:**
- Canonical project/EA version: `1.1.0` (SemVer).
- MQL5 Market metadata uses the required `XXX.YYY` representation. Mapping: `MAJOR.(MINOR × 100 + PATCH)`, with the right-hand component zero-padded to three digits.
- Example: SemVer `1.1.0` maps to `#property version "1.100"`.
- Supported mapping bounds are MAJOR >= 1, MINOR 0–9, PATCH 0–99. The canonical project version remains SemVer; the mapped property value is not a second project version source.

**Acceptance:** version mapping is explicit, drift tests pass, and changelog accurately reflects delivered changes.

### WP-07 — CsvWriter robustness
**Finding:** GS-11 · **Priority:** P1

1. Sanitize all free-form string fields that can corrupt CSV structure.
2. Check folder creation, file open, write, and seek results.
3. Do not report successful initialization when file setup fails.
4. Prevent empty-path/empty-identity manifest writes after failed initialization.
5. Review `OnDeinit` reason handling and prevent duplicate manifest writes for one logical run.
6. Detect possible run identity collisions.
7. Use symbol-specific digits/tick metadata rather than chart-dependent metadata.
8. Validate CSV header, row width, field semantics, and sentinel documentation.

**Acceptance tests:** parallel instances; open/write failures; INIT_FAILED; chart and parameter changes; delimiter/newline strings; run identity collision; header/row-width checks; symbol metadata checks.

Runtime-dependent findings must be verified by Owner in MT5. Telemetry remains passive and must not change trading decisions. Any CSV schema change requires review against G-23/G-26.

### WP-08 — Enum and CSV token contract
**Finding:** GS-12 · **Priority:** P2

1. Inventory existing enums.
2. Define explicit enum-to-external-token mapping.
3. Keep internal enum names separate from CSV tokens.
4. Add explicit enum-to-string functions and exhaustive tests.
5. Finalize token taxonomy only after Owner approval.

**Acceptance:** every logged enum value has an explicit, tested mapping consistent with the approved ADR token taxonomy.

### WP-09 — Repository hygiene and evidence
**Finding:** GS-14 · **Priority:** P1 inventory; P2 repository action

1. Inventory the tracked ZIP: filename, size, available date, SHA-256, contents, and overlap/unique content versus HEAD.
2. Reconcile the nested project structure and root-level CI configuration.
3. Present the inventory to Owner.
4. Move/delete/restructure nothing until explicit Owner approval.
5. Create `docs/audit/evidence/` only when actual compile, parity, CI, or runtime evidence is ready to store.

**Acceptance:** inventory is complete; Owner decision is recorded; no archive is removed without approval; evidence references actual artifacts and commit identity.

### WP-10 — Git ignore and shared test vectors
**Finding:** GS-15 · **Priority:** P2

1. Add a narrow exception for official .set fixtures.
2. Keep personal/local .set files ignored.
3. Establish one shared source of test vectors for Python and MQL5.
4. Ensure fixture changes are visible to Git.

**Acceptance:** official fixtures are trackable, local files remain ignored, and Python/MQL5 consume the same vector data.

### WP-11 — Documentation reconciliation
**Finding:** GS-16 · **Priority:** P2

1. Relabel `docs/param-hash.md` as a legacy implementation note in README.
2. Ensure legacy documentation is not described as the approved G-22 contract.
3. Update stale CI references in ADR-CODING-B0.
4. Check relevant internal links.
5. Clearly distinguish legacy behavior, approved architecture, proposed plans, and implemented/verified behavior.

**Acceptance:** documentation claims match the approved contract and actual evidence.

## 4. Execution order

| Order | Work package | Dependency |
|---:|---|---|
| 1 | WP-01 CI diagnosis | CI logs |
| 2 | WP-04 Include lint | None |
| 3 | WP-10 Git ignore/shared vectors | None |
| 4 | WP-06 Version consistency | Version mapping |
| 5 | WP-11 Documentation reconciliation | Current documentation |
| 6 | WP-03 .set reader | Owner policy and MT5 fixtures |
| 7 | WP-05 Constants/logic manifest | Manifest decision and G-28 |
| 8 | WP-08 Enum/CSV tokens | Owner taxonomy |
| 9 | WP-07 CsvWriter | Tests and MT5 validation |
| 10 | WP-02 Hash migration | G-22 numeric/canonicalization decisions |
| 11 | WP-09 Repository hygiene | Inventory and Owner authorization |
| 12 | Re-audit | Evidence and exact remediation commit |

Design work may proceed in parallel, but implementation at a hold point must wait for the relevant Owner decision.

## 5. Project Owner decisions

| ID | Decision required | Package |
|---|---|---|
| DEC-01 | Numeric scale per optimized parameter | WP-02 |
| DEC-02 | Numeric tolerance per parameter | WP-02 |
| DEC-03 | Excess-precision rejection policy | WP-02 |
| DEC-04 | **APPROVED 2026-12-21** — enforce parameter steps only for optimizer-grid generation/validation; do not reject or round general `.set` values solely for being off-grid | WP-03 |
| DEC-05 | **APPROVED 2026-12-21** — reject duplicate occurrences of any recognized optimized parameter, including repeated identical keys and alias/canonical collisions | WP-03 |
| DEC-06 | **APPROVED 2026-12-21** — reject assignment keys other than the 11 optimized parameters and two known provenance inputs (`InpHistorySource`, `InpTesterModel`) | WP-03 |
| DEC-07 | Logic manifest structure and versioning | WP-05 |
| DEC-08 | Constants hash status and `log_floor` membership under G-28 | WP-05 |
| DEC-09 | APPROVED 2026-12-21 — retain `goldscalper-ea.zip` as a temporary historical snapshot; do not extract, move, delete, or overwrite it | WP-09 |
| DEC-10 | Final RejectReason/ExitReason and CSV token taxonomy | WP-08 |

No numeric default or policy value is introduced by this ADR.

### DEC-09 — Owner decision record (2026-12-21)

**APPROVED:** retain the tracked root archive `goldscalper-ea.zip` as a temporary historical snapshot. The archive remains unchanged at its current path. This approval does not authorize extraction into the active project, content restoration, overwrite, relocation, deletion, or restructuring. Any future change to archive custody or repository layout requires a separate explicit Owner decision.

### DEC-05 — Owner decision record (2026-12-21)

**APPROVED:** the `.set` reader must reject a file when any of the 11 recognized optimized parameters occurs more than once. Duplicate detection is performed after alias-to-canonical-name resolution. This includes:
- Repeating the same source key.
- Providing both an alias and its canonical parameter name for the same optimized parameter.

The reader must fail closed with a parse error. The diagnostic identifies the file, canonical optimized parameter, both source key names, and both line numbers. Neither first-write-wins nor last-write-wins is permitted.

**Boundary:** this decision applies only to duplicate occurrences of the 11 optimized parameters. It does not decide duplicate handling for known non-optimized provenance inputs. Unknown assignment-key handling is governed separately by DEC-06. Step semantics are governed separately by DEC-04.

### DEC-06 — Owner decision record (2026-12-21)

**APPROVED:** the `.set` reader must reject any assignment key that is neither:
- One of the 11 recognized optimized parameters (alias or canonical key); nor
- One of the two known non-optimized provenance inputs: `InpHistorySource` and `InpTesterModel`.

The two provenance inputs are accepted as recognized EA inputs but are excluded from the returned optimized parameter dictionary and therefore from `param_hash`. Any other `key=value` assignment causes a hard parse error. The diagnostic identifies the filename, line number, and unknown key.

**Boundary:** this decision does not change the existing handling of blank/comment/non-assignment lines. It does not decide duplicate handling for the two known provenance inputs. Step semantics are governed separately by DEC-04.

### DEC-04 — Owner decision record (2026-12-21)

**APPROVED:** parameter step constraints apply only when generating or validating an optimizer grid. They are not mandatory validation rules for every input `.set` file.

Consequences:
- The `.set` reader must not reject a value solely because it is not aligned to the optimizer step.
- The reader must preserve the supplied value; silent rounding or normalization to the grid is prohibited.
- The existing `case_05.set` value `InpMinSwingM5Atr=0.25` is accepted unchanged even though the recorded optimizer step is 0.1.
- Optimizer-grid generation/validation must enforce the declared step when that component is implemented.

**Boundary:** this decision resolves step alignment only. It does not introduce a new range-validation rule and does not approve decimal precision, scaled-integer scales, comparison tolerance, or any strategy/default/range/step value change. The locked parameter inventory remains an unchanged historical baseline.

## 6. Owner validation

Project Owner is responsible for MetaEditor and MT5 validation.

Required evidence:

### MetaEditor
- Compile `GoldScalper.mq5`.
- Compile `ParamHashParity.mq5`.
- Record MetaEditor/build version.
- Record error and warning counts.
- Preserve compile logs.

### Hash parity
- Run `ParamHashParity.mq5`.
- Preserve output.
- Compare against Python.
- Use approved serialization and actual runtime constants hash.

### Runtime telemetry
- Run relevant CsvWriter tests.
- Preserve CSV output.
- Verify header, row width, numeric formatting, run identity, and manifest lifecycle.
- Record untested or failed cases.

No gate may be marked PASS based only on static inspection.

## 7. B0 acceptance gates

| Gate | PASS requirement |
|---|---|
| G1 — MetaEditor | Required files compile and evidence is preserved |
| G2 — Lint | All sources covered and lint passes in CI |
| G3 — Hash parity | Python/MQL5 parity proven with approved vectors and actual constants hash |
| G4 — CI | CI is green on the exact audited commit |
| G5 — Repository hygiene | Archive inventory and Owner decisions complete; audit evidence available |

Gate status changes only when supported by actual evidence. SKELETON modules remain deferred scope, not failures unless a written scope requirement is violated.

## 8. Audit handoff

After implementation:

1. Implementer supplies changed-file list and full commit SHA.
2. Owner supplies MetaEditor and MT5 evidence.
3. ChatGPT checks conformance to ADRs and Owner decisions.
4. ChatGPT Audit Chat performs a separate technical audit of the new exact commit under GOV-01 Revised.
5. Re-audit covers workstreams A–F, including A–D not fully audited in the previous pass.
6. New findings are recorded separately and do not silently modify locked decisions.

Implementation handoff must include commit SHA, work packages, changed files, resolved GS findings, test commands/results, MetaEditor evidence, MT5 evidence, and remaining open items.

## 9. Approval and authorization

**Status: APPROVED — Project Owner approval received 2026-12-20.**

Approval authorizes execution of the work packages within this document's scope.

- WP category A may proceed.
- WP category B may proceed only after the corresponding decision is explicitly recorded.
- WP category C requires Owner validation evidence.
- No strategy or parameter change is authorized by this ADR.
- No archive move/deletion is authorized without the separate explicit decision required by WP-09.

**End of ADR-CODING-REMEDIATION-B0 v0.1**

## 10. Review governance addendum — GOV-01 Revised (2026-12-26)

The Project Owner approved the Owner-Led Review Policy at `docs/governance/owner-led-review-policy.md`. For future PR acceptance, a non-author human reviewer is not mandatory because the project has no external review team. The former Step 4 in §8 requiring an Independent Audit Team as a separate human team is superseded by exact-SHA ChatGPT technical audit under the separate Build Chat / Audit Chat workflow.

This does not weaken the technical evidence requirements in this ADR. Exact commit identity, CI, coding-contract tests, Owner-supplied MetaEditor/MT5 evidence, and documented audit findings remain distinct. The Project Owner alone accepts the result and explicitly authorizes merge. ChatGPT must not submit or claim a GitHub human APPROVE review.
