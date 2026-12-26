# Exact-SHA Re-Review — PR #8 Immutable-History Follow-up Remediation

**Repository:** yudhaforex88-cmyk/goldscalper-ea  
**Pull Request:** #8  
**Audit date:** 2026-12-26  
**Review type:** Internal Technical Review — Exact-SHA re-review  
**Overall disposition:** **INCONCLUSIVE — incremental technical remediation verified; PR-event CI and governance enforcement remain open.**

## 1. Exact review target

- Base branch: `docs/g22-document-control`
- Exact Base SHA: `ae207978704e97fb2fa92b0cd28292a794ecfc713a83731e37cf81c5a3cdb14b`
- Head branch: `docs/b1-account-clock-design`
- Exact Head SHA: `a4e1ccbacf073438dcf369074800e1a740a59d43d12bcf40bf7dfb556b087357`
- Previously audited Head: `be24c0502a53586c1e01494bf9d34c64bda430ca231eaa7a8fc8dd5d6878d279`
- Previous audit report: `goldscalper-ea/docs/audit/chat-technical-follow-up-review-pr-8-immutable-history-2026-12-26-be24c050.md`
- Previous report publication commit: `bc0cbfbc449dca3beac3985661cb6395676451b61869f2320c05867fd99213fc`

Live branch refs were independently read and matched the exact requested Base and Head. PR #8 remains Open, Ready for Review (not Draft), and Not Merged. GitHub reports `mergeable=false`.

The PR API's `base.sha` is `3d7bf1c193992c21afb48b4eb1d128478646c29a2dfaacd7894ce3d0964f90ac`, which equals the compare merge-base, not the live Base branch tip `ae207978...`. The exact supplied live branch Base was used; the PR metadata SHA was not substituted.

## 2. Exact diff and scope control

### 2.1 Exact Base-to-Head comparison

GitHub compare for the supplied live Base SHA and exact Head SHA returned:

- Status: `diverged`
- Ahead: 70 commits
- Behind: 4 commits
- Merge-base: `3d7bf1c193992c21afb48b4eb1d128478646c29a2dfaacd7894ce3d0964f90ac`
- Changed files: 28

This broader comparison includes the earlier PR #8 work and the branch divergence from the live Base. It is not the incremental remediation scope.

### 2.2 Incremental comparison from previous audited Head

Compare `be24c0502a53586c1e01494bf9d34c64bda430ca231eaa7a8fc8dd5d6878d279` to `a4e1ccbacf073438dcf369074800e1a740a59d43d12bcf40bf7dfb556b087357` returned exactly two commits and exactly these two changed paths:

| Path | Additions | Deletions | Result |
|---|---:|---:|---|
| `goldscalper-ea/tests/python/test_lint_docs.py` | 18 | 7 | Modified |
| `goldscalper-ea/docs/governance/PROJECT-CONTINUITY-CHECKPOINT.md` | 41 | 0 | Modified |

No other path changed in this incremental range. The two commits are:

1. `9c5182c1d80452796a2ebb98142245609fb82155976476f3a2bf0938d9739fbe` — test assertion hardening.
2. `a4e1ccbacf073438dcf369074800e1a740a59d43d12bcf40bf7dfb556b087357` — checkpoint §18 append.

No source, strategy, parameter, ADR, specification, governance section outside the requested checkpoint append, A11, A12, or trusted Base manifest was modified in this incremental range.

## 3. AUD-PR8-IH-01 — Immutable-history integrity and trusted Base

**Disposition: VERIFIED.**

### 3.1 Historical audit report identity

The protected historical report is:

`goldscalper-ea/docs/audit/chat-technical-review-pr-8-f01-f02-a12-2026-12-25-4a785b8a07a4.md`

The report has the same Git blob on the previous audited Head and current Head. Its repository-returned Git blob SHA is:

`6ddd478a5229e961d291a01a2b1cabed70caf674e508987125b80b53b0cac492`

The independently calculated raw-content SHA-256 is:

`b41ec3c429f9eb596c57faee4d7f3b2f27705d07bf697993a0bc8793c1b4c38d`

The raw SHA-256 matches the trusted manifest pin exactly. **Correction to the handoff identity:** the Git blob literal supplied in the request differs from the repository-returned blob literal in the internal nibble sequence (`...a01b2a1...` supplied versus `...a01a2b1...` returned). The file's actual raw SHA-256 matches the trusted manifest. This is recorded as a reference-literal discrepancy, not evidence of changed report content.

### 3.2 A11 and A12

The following blob identities match the requested values and are unchanged between previous Head `be24c050...` and current Head `a4e1ccba...`:

- A11: `c50525cd94cc9ce315148fece8c99fff5dcad1539813aa6c3d86f76aa773973d`
- A12: `235633255df3e5b2560d5cfceddcc21c41f2c3dbc09df2ef7465a1a36bbba27c`

### 3.3 Trusted Base manifest

At exact Base `ae207978...`, the manifest path is:

`goldscalper-ea/docs/audit/legacy-history-exceptions-2026-12-25.json`

Its Git blob is exactly:

`ff7c7b1c7f9d870c141e7d16b3901f594e21427764b46dca14efbef08ede950d`

The manifest is present in the trusted Base and absent from the candidate Head tree. The current `scripts/lint_docs.py` implementation:

- checks whether the manifest exists in `base_ref`;
- retrieves its bytes using `git show <base_ref>:<trusted-path>`;
- parses the trusted Base contents, not the candidate working-tree manifest.

The tests also exercise both trust boundaries: a candidate-only self-authorizing manifest loads as empty when absent from Base, and a candidate working-tree edit cannot override the manifest loaded from Base. Manifest modification and deletion are rejected by append-only enforcement tests.

The manifest's legacy exception entry pins the protected report's raw SHA-256 to the value above. The raw digest matches the report content at the exact current Head.

## 4. AUD-PR8-IH-02 — Parser regression assertion hardening

**Disposition: VERIFIED.**

The exact current test file contains:

- A parameterized top-level non-object payload test for `[]`, `"not-an-object"`, and `None`.
- Each case asserts `pytest.raises(ValueError, match="legacy history exception manifest must be an object")`.
- The malformed field test is parameterized across all four required entry fields and uses `pytest.raises(ValueError, match=diagnostic)`, not the previous broad `(TypeError, ValueError)` assertion.

The exact diagnostics asserted are:

| Field | Required diagnostic |
|---|---|
| `path` | `field 'path' must be a string` |
| `initial_addition_commit` | `field 'initial_addition_commit' must be a string` |
| `permitted_modification_commits` | `field 'permitted_modification_commits' must be an array of strings` |
| `final_content_sha256` | `field 'final_content_sha256' must be a string` |

The parser contains the corresponding explicit type checks and raises `ValueError` with those diagnostics before downstream operations. The strict exception type and message assertions fail if that validation is removed and a different downstream exception is raised.

Push CI #458 ran the full test suite on the exact current Head and reported **122 passed in 0.57s**. This supports the test implementation and execution result; it does not substitute for the missing PR-event CI described below.

## 5. AUD-PR8-IH-03 — Checkpoint freshness

**Disposition: VERIFIED.**

Checkpoint §18 was inspected on exact Head `a4e1ccba...`. It records all requested prior-audit facts:

- Exact Base SHA `ae207978...`.
- Previously audited Head SHA `be24c050...`.
- Push CI #456, run ID `51808447555`.
- 119 tests passed.
- The prior PR CI evidence gap and the non-substitutability of old PR CI #450.
- Previous Audit Chat disposition **INCONCLUSIVE**.
- Previous report path and publication commit `bc0cbfbc...`.
- The two-file remediation scope and protected artifacts excluded from Build changes.
- Governance status: PR #8 Open / Ready for Review / Not Merged; no finding closed by Build Chat; Owner retains acceptance and merge authority.

The exact incremental checkpoint diff is 41 insertions and zero deletions. The checkpoint commit patch appends §18 after the prior content; the previous sections were not rewritten in this incremental change.

## 6. CI evidence and PR-event investigation

### 6.1 Workflow configuration

The exact-Head workflow file `.github/workflows/ci.yml` declares an unfiltered `pull_request:` trigger alongside `push` and `workflow_dispatch`. The workflow is enabled (workflow ID `460038195`, state `active`).

Its PR path checks out `github.event.pull_request.head.sha`, fetches `GITHUB_BASE_REF`, and runs the documentation/immutable-history linter against `origin/GITHUB_BASE_REF`. The push path instead uses `BEFORE_SHA` as its linter base when available. These are distinct validation paths.

### 6.2 Push CI #458

The workflow run lookup returned:

- Run: #458
- Run ID: `51818184194`
- Event: `push`
- Exact Head: `a4e1ccbacf073438dcf369074800e1a740a59d43d12bcf40bf7dfb556b087357`
- Status/conclusion: completed / SUCCESS

The job `python-and-source-lint` completed successfully. The run log confirms:

- Python syntax step: completed successfully.
- MQL5 include dependency lint: completed successfully.
- Documentation, immutable-history, and change-impact lint: completed successfully.
- Pytest: `122 passed in 0.57s`.

### 6.3 PR-event CI status

The exact-commit lookup for event `pull_request` returned **zero workflow runs** for SHA `a4e1ccba...`. The all-events lookup for that exact SHA returned only Push CI #458.

PR CI #450 is not applicable: its event is `pull_request`, but its Head SHA is `2c783b591e1753eab680bf550ddd2386d17f5e8933edd490d548d5b0524fd807`, not the reviewed Head.

The latest two commits, including exact Head `a4e1ccba...`, appear in the PR commit list. PR metadata was updated after the Head commit. This confirms the latest branch update is reflected in PR #8. However, the available PR timeline does not expose a definitive webhook-delivery record proving that a `pull_request.synchronize` event was emitted and processed.

**Cause classification:** no PR-event workflow run is registered for the exact Head. The evidence does not distinguish whether the event was not delivered, was skipped before run creation, or failed to register. The unfiltered trigger and enabled workflow make a trigger-filter explanation unsupported. No definitive root cause is asserted.

**CI gate assessment:** Push CI #458 is valid exact-Head push evidence, but it is not PR-event evidence and does not demonstrate that the PR-specific linter path was executed against `origin/docs/g22-document-control` at the live Base SHA. The missing PR-event run therefore remains a material validation gap and blocks the final CI evidence gate. It does not invalidate the verified parser assertions or artifact identities.

## 7. Additional governance finding

**AUD-PR8-GOV-01 — Branch protection / required-check enforcement not configured (OPEN).**

The GitHub Branch API returned `protected=false` and `protection.enabled=false` for both:

- `docs/g22-document-control`
- `docs/b1-account-clock-design`

Both protection payloads report required-status-check enforcement `off` with no required contexts/checks. The repository rulesets endpoint returned an empty list.

On the evidence available from these endpoints, the PR CI gate is not enforced by branch protection or a repository ruleset. This is separate from the missing PR-event run. It conflicts with the PR's stated pre-merge governance gate requiring verification of branch protection and required checks. Project Owner/Build Chat must resolve this governance condition before merge; Audit Chat did not change repository settings.

## 8. Findings and final disposition

| Item | Disposition | Basis |
|---|---|---|
| AUD-PR8-IH-01 | **VERIFIED** | Trusted Base manifest, exact report raw digest, A11/A12 blob identity, and append-only protections confirmed. |
| AUD-PR8-IH-02 | **VERIFIED** | Strict parser regression assertions and exact diagnostics confirmed; exact-Head push CI reports 122 passing tests. |
| AUD-PR8-IH-03 | **VERIFIED** | §18 contains required historical facts and is append-only relative to previous checkpoint. |
| AUD-PR8-IH-04 | **OPEN — evidence gap** | No PR-event CI run registered for exact Head; cause undetermined. |
| AUD-PR8-GOV-01 | **OPEN — governance gap** | Branch protection and required-status enforcement are disabled; repository rulesets list is empty. |

**Overall Audit Chat disposition: INCONCLUSIVE.**

The incremental technical remediation for IH-01, IH-02 and IH-03 is verified. The review cannot grant final readiness for Owner acceptance because exact-Head PR-event CI evidence is unavailable and repository branch/ruleset enforcement is not configured. GitHub also currently reports PR #8 as not mergeable. These are blockers to final CI/governance acceptance, not findings that the verified parser tests or protected report content are defective.

PR #8 must remain unmerged. No merge, source implementation, strategy change, history rewrite, ref manipulation, PR state toggle, or CI-event manufacturing is authorized by this report. Project Owner retains final acceptance and merge authority.

## 9. Build Chat handoff — ready to copy

```text
BUILD CHAT — PR #8 — FOLLOW-UP FROM AUDIT CHAT
Repository: yudhaforex88-cmyk/goldscalper-ea
PR: #8

Audit target reviewed:
Base ae207978704e97fb2fa92b0cd28292a794ecfc713a83731e37cf81c5a3cdb14b
Head a4e1ccbacf073438dcf369074800e1a740a59d43d12bcf40bf7dfb556b087357

Audit report:
goldscalper-ea/docs/audit/chat-technical-re-review-pr-8-immutable-history-2026-12-26-a4e1ccba.md

Disposition:
- IH-01 VERIFIED.
- IH-02 VERIFIED.
- IH-03 VERIFIED.
- IH-04 OPEN: no pull_request event run for exact Head; root cause undetermined.
- GOV-01 OPEN: branch protection/required checks disabled; repository rulesets list empty.
- Overall INCONCLUSIVE. Do not merge PR #8.

Required follow-up:
1. Investigate why the unfiltered, enabled pull_request workflow has no
   PR-event run for the reviewed exact Head. Inspect available Actions
   diagnostics and event history. Do not claim a root cause without proof.
2. Obtain genuine PR-event validation for the then-current exact PR Head.
   Record the exact SHA, run ID, event type, conclusion and job evidence.
   Push CI is not a substitute for PR CI because the PR path lints against
   origin/GITHUB_BASE_REF while the push path uses BEFORE_SHA.
3. Present the branch-protection finding to Project Owner. The observed
   Base and Head branches both report protected=false, protection.enabled
   false, required checks enforcement off, and the repository rulesets
   endpoint returns []. Do not change settings without Owner authorization.
4. Verify PR mergeability and all formal review/required-check gates after
   the CI and governance issues are resolved.
5. Do not rewrite history, manipulate refs, toggle PR state, or manufacture
   a CI event. Do not merge PR #8.
6. Do not reopen IH-01/IH-02/IH-03 absent new contradictory evidence.
   Project Owner retains acceptance and merge authority.

Audit Chat made no source, test, strategy, ADR, specification, or governance
changes. Only this append-only audit report is being published.
```

---
**Audit boundary:** this report evaluates the immutable-history follow-up and its CI/governance evidence only. It is not an audit of the B1 Account & Clock design or trading implementation.
