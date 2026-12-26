# GoldScalper EA — Handoff Checkpoint

**Checkpoint date:** 2026-12-20 (WITA)  
**Repository:** `yudhaforex88-cmyk/goldscalper-ea`  
**Branch:** `build/b0-foundation`  
**Latest known commit at checkpoint:** `729d8a8e47ed0bab1af780e733fa3fff18aecb6abc4c7dbf50ae92c0871a395e`

## 1. Purpose and working agreement

This checkpoint is the handoff baseline for continuing work in a new conversation. Do not restart the project discussion or reinterpret previously approved decisions.

- Assistant coordinates architecture, ADRs, coding plans, and approved implementation work.
- Independent Audit Team performs the separate audit; the user supplies its report.
- Project Owner makes final decisions and approves scope/policy changes.
- User compiles and tests directly in MetaEditor MT5.
- Never claim MetaEditor compilation or runtime validation succeeded without evidence from the user.
- Do not change strategy logic, trading rules, or parameter values without explicit Owner approval.
- SKELETON modules are deferred scope, not automatic failures unless an explicit B0 requirement is violated.

## 2. Approved baseline and governance

- `ADR-CODING-REMEDIATION-B0` v0.1 is APPROVED (2026-12-20), following Owner's “Setuju, lanjutkan”.
- The ADR defines remediation work packages WP-01 through WP-11 and preserves the locked project decisions.
- G-22 is approved:
  - `param_hash`: canonical optimized parameter vector only (exactly 11 optimized inputs).
  - `constants_hash`: behavior-affecting constants manifest.
  - `logic_hash`: versioned strategy logic/contracts manifest.
  - `run_fingerprint`: exact config/build identity.
  - `compatibility_key`: pooling compatibility dimensions.
  - `run_key`: one execution identity.
  - Scaled-integer canonicalization; reject excess precision; no silent rounding.
  - Per-parameter scales, comparison tolerance, and serialization details remain OPEN pending inventory review and Owner approval.
- Hash migration (WP-02) must not proceed until the required Owner decisions are resolved and a separate implementation plan is approved.

## 3. Latest implementation state

Latest known branch commit: `729d8a8e47ed0bab1af780e733fa3fff18aecb6abc4c7dbf50ae92c0871a395e`.

Changes currently present on the branch:
- `.github/workflows/ci.yml`: checkout action pinned to immutable commit for actions/checkout v6.0.3 to address SHA-256 repository checkout failure.
- `goldscalper-ea/scripts/lint_includes.py`: recursive lint coverage under `src/MQL5`, including Scripts; standard-library angle-bracket includes distinguished from project includes.
- `goldscalper-ea/.gitignore`: explicit exception for official parameter fixtures under `tests/fixtures/param_hash/*.set`.
- `goldscalper-ea/tests/python/test_version_contract.py`: version contract test. It assumes the current MQL5 version mapping convention (`0.1.0-b0` maps to `0.10`); confirm this convention with Owner if it becomes disputed. No version value itself was changed.
- `goldscalper-ea/CHANGELOG.md`: records the B0 remediation changes.

No MQL5 strategy logic, trading rules, strategy parameter values, or SKELETON modules were changed in this remediation batch.

Relevant commits:
- ADR: `f89cfa7ea16d6d48d12752c90095e1fd599a35d37d5acd57a30bf2e748151592`
- Checkout fix: `1a865c4f70efbbd78cb3b2808159e86c8e9c09166ee73b998807c99cacb39096`
- Lint: `56a0158d4a0d2e1c38a8000d35fdf3b4e917068eb74d0540afebcdab6c0bab2f`
- Gitignore: `125fdf94557db1e136338d47939707d3478ddc13a4b1b0e22ab4e482c834bc14`
- Version test: `961a210c6834c7712a14dc8aeef15f67c98b9329790187619e79dfb547a6b277`
- Changelog/latest known HEAD: `729d8a8e47ed0bab1af780e733fa3fff18aecb6abc4c7dbf50ae92c0871a395e`

## 4. CI status at checkpoint

Workflow run #139:
https://github.com/yudhaforex88-cmyk/goldscalper-ea/actions/runs/50597569363

Last observed job state:
- checkout using pinned actions/checkout v6.0.3: completed successfully.
- setup Python: completed successfully.
- install test tools: in progress at last observation.
- Python syntax, include lint, and pytest: not yet confirmed at last observation.

Therefore, **CI overall is not yet recorded as PASS in this checkpoint**. Recheck run #139 against the exact latest branch HEAD before reporting CI status. Run #132 was queued on an older commit and used the old checkout action; it is not evidence for the checkout fix.

Previous CI #131 failed before tests due to:
`fatal: mismatched algorithms: client sha1; server sha256`.
The checkout action pin was applied to address that failure.

## 5. Validation gates

Last audit baseline (HEAD `c1be19adc667eb461a51420349300192e407cfbeadbe43086b73b0fbb5d5a990`) reported:
- G1 MetaEditor compile: NOT VERIFIED.
- G2 include lint: PARTIAL at that time (Scripts omitted); new recursive lint implementation is now on branch, pending CI confirmation.
- G3 MQL5/Python parity: NOT VERIFIED.
- G4 CI: FAIL at that time; checkout fix now needs final run confirmation.
- G5 repository hygiene: NOT PASSED at that time; not all hygiene items have been addressed.

The audit report was provided by the user as `GoldScalper_EA_Audit_Report_c1be19a.md`. It is evidence tied to the older audit HEAD, not automatically proof of the latest HEAD.

## 6. Owner decisions still open

Do not guess or silently decide:
- WP-03: policy for duplicate keys and unknown keys in .set files.
- WP-03: five genuine MT5-exported .set fixtures are needed to validate native encoding/format (MT5 often exports UTF-16 LE).
- GS-07: whether parameter step constraints apply to all .set validation or only optimizer grids (fixture `case_05.set` uses `InpMinSwingM5Atr=0.25`, range 0.2–0.5, step 0.1).
- GS-08: constants manifest structure, provisional constants hash, and `log_floor=25` status (G-28 remains OPEN).
- GS-12: final enum/CSV token taxonomy.
- WP-02: per-parameter scaled-integer scales, tolerance, and serialization contract.
- WP-09 / GS-14: inspect tracked ZIP/repository structure; do not move or delete archives without explicit Owner authorization.
- WP-06: confirm the MQL5 version mapping convention if Owner requires a different mapping.

## 7. Next actions after user's MetaEditor test

1. User sends the exact MetaEditor compile result, including error/warning counts and any messages. If possible include screenshot or copied compiler output, plus the tested commit/branch.
2. Recheck CI run #139 and confirm it ran against the intended latest HEAD; retrieve logs for any failed step.
3. Record G1 only from the user's actual MetaEditor evidence. Do not infer MQL5 compile status from Python CI.
4. If CI lint/tests pass, mark only the relevant gates as passed; G3 parity and G5 hygiene remain separate gates.
5. Continue with the next approved work package only after checking dependencies and Owner decisions. WP-03 requires the .set policy and real MT5 fixtures. WP-02 remains blocked on G-22 numeric/serialization decisions.
6. Keep independent audit work separate. After implementation, provide the exact commit and changed-file list for the Audit Team.

## 8. Suggested first message in the new conversation

“Lanjutkan proyek GoldScalper EA dari checkpoint `docs/HANDOFF-CHECKPOINT-2026-12-20.md` pada branch `build/b0-foundation`. Jangan ulang pembahasan sebelumnya dan jangan mengubah keputusan terkunci. Saya akan mengirim hasil compile/test MetaEditor MT5. Periksa dulu status CI run #139 terhadap HEAD terbaru, lalu cocokkan hasil saya dengan gate G1–G5 dan tentukan langkah berikutnya sesuai ADR-CODING-REMEDIATION-B0. Audit tetap dilakukan tim terpisah.”

