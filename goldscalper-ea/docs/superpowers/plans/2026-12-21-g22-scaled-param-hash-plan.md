# GoldScalper G-22 scaled parameter hash implementation plan

**Status:** Approved for implementation by explicit owner approval, 2026-12-21  
**Spec:** docs/amendments/ADR-002-A07-parameter-scale-and-ULP.md  
**Branch:** feat/g22-scaled-param-hash  
**Base:** PR #3 head 4a7973644f07517792137379b44668d134aed8f727ca16214fffce0f79aaaac7

## Goal

Replace the legacy combined V1 hash with the approved G-22 V2 parameter-only hash. Python and MQL5 must canonicalize the same 11 optimized inputs to the same scaled-integer payload and SHA-256. Invalid precision is rejected; values are never silently rounded.

## Global constraints

- ADR-002 is normative; A07 is incorporated there.
- Do not edit locked parameter inventory v0.1.
- Do not change strategy logic, defaults, ranges, optimizer steps, or trading behavior.
- Preserve DEC-04 off-grid .set values unchanged; preserve DEC-06 allowlist.
- param_hash contains exactly 11 optimized inputs; provenance is excluded.
- Keep legacy V1 behavior documented as historical evidence only.
- Do not claim genuine MT5-exported fixtures unless provenance is verified.
- MetaEditor compile and runtime parity remain external MT5 evidence gates.
- Do not merge PR #3.

## Implementation tasks

### Task 1 — Python canonicalizer (TDD)
- Add tests for the exact V2 payload and hashes before implementation.
- Load the version, per-parameter scales, and parity vectors from the shared MQL5 header ParamHashContract.mqh; apply binary64 one-ULP validation.
- Parse decimal tokens without locale dependence; reject invalid, non-finite, excess-precision, fractional-integer, missing, and overflow inputs.
- Remove constants/version fields from the parameter hash API and payload.
- Keep .set provenance inputs accepted but excluded from the vector/hash.
- Verify order independence, off-grid 0.25 preservation, and provenance invariance.

### Task 2 — MQL5 canonicalizer (TDD by shared vectors)
- Include the shared ParamHashContract.mqh; use its scale macros and a binary64 bit reinterpretation helper to compare unsigned bit distance.
- Scale the seven double parameters and validate within one ULP before conversion to signed 64-bit canonical integers.
- Build exactly the V2 UTF-8/LF payload with 11 key/value lines after the version header.
- Exclude constants and software versions.
- Preserve SHA-256 implementation and fail closed on invalid input.

### Task 3 — Shared parity vectors
- Regenerate the five expected vectors from the approved V2 payload.
- Make Python load the shared values/hashes from ParamHashContract.mqh and make ParamHashParity.mq5 include the same header; do not duplicate scale/vector literals.
- Add boundary vectors for exact, one-ULP accepted, and greater-than-one-ULP rejected cases.
- Mark existing .set fixtures as provenance-unverified unless an MT5 export record is supplied.

### Task 4 — Documentation and CI
- Update docs/param-hash.md to distinguish V1 legacy from V2 normative.
- Update B0 coding contract/roadmap and decision register to close only numeric G-22 sub-items.
- Run Python syntax, pytest, include lint, and CI on this branch.
- Record MetaEditor and MT5 evidence as pending until the owner compiles both EA and parity script in MT5.

## Acceptance

- Python tests pass, including red/green evidence for precision and membership changes.
- MQL5 parity script compiles and prints all shared V2 vectors PASS in the owner's MT5 environment.
- CI checks the Python suite and include lint successfully on the exact branch commit.
- .set origin status, MetaEditor compile, archive reconciliation, and remaining B0 gates are reported separately.
- PR remains draft/not ready to merge until independent audit and all B0 gates are satisfied.

## Review focus

- No silent rounding or scale collision.
- ULP comparison is a true IEEE-754 bit-distance comparison, not fixed epsilon.
- Python and MQL5 have identical acceptance boundaries and payload bytes.
- No provenance field leaks into param_hash.
- No changes to locked inventory or strategy behavior.
