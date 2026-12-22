# Historical MT5 G-22 evidence — pre-remediation snapshot

This record documents owner-supplied results for the source snapshot before independent-review remediation. It is retained for history and must not be treated as compile/parity evidence for `fix/g22-independent-review-remediation`.

- MetaEditor / terminal version reported: 5.0.0.6410.
- `GoldScalper.mq5`: 0 errors, 0 warnings.
- `ParamHashParity.mq5`: 0 errors, 0 warnings.
- Five GS-PARAM-HASH-V2 golden vectors and the ULP cases in the earlier script: PASS.
- The experiment did not establish complete optimizer behavior for all seven optimized double inputs.
- Subsequent source changes to CSV schema and initialization lifecycle invalidate use of this record as evidence for the remediation HEAD.

A new commit-bound evidence record must be created after owner-side compile/runtime validation.
