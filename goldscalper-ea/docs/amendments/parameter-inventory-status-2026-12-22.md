# Parameter Inventory Status Addendum — 2026-12-22

**Status:** Informational clarification; no parameter or strategy value is changed.  
**Baseline retained:** `docs/parameter-inventory.md`  
**Normative approval:** ADR-002 §8.4 and ADR-002-A07, approved/incorporated 2026-12-21.

## 1. Purpose

`docs/parameter-inventory.md` is the locked baseline snapshot for parameter names, types, defaults, ranges, and optimizer steps. Its §8 records the work required before numeric scales were approved at the time that snapshot was written. That text remains part of the historical baseline and must not be read as the current status of G-22 numeric canonicalization.

## 2. Current approved state

- G-22 parameter identity uses `GS-PARAM-HASH-V2`.
- Exactly 11 optimized parameters are in the V2 identity vector.
- The current source defines 6 optimized `double` inputs and 5 optimized `int` inputs.
- Per-parameter scales, canonical ordering, and maximum one-ULP binary64 acceptance are approved and incorporated in ADR-002 §8.4 through A07.
- The shared implementation contract is `src/MQL5/Include/GoldScalper/Config/ParamHashContract.mqh`.
- Current EA input declarations and defaults are in `src/MQL5/Include/GoldScalper/Config/Inputs.mqh`.

## 3. What this clarification does not change

This addendum does not:
- revise the locked parameter inventory snapshot;
- change any default, range, optimizer step, or strategy value;
- add a seventh optimized double input;
- authorize any new optimized input or membership change;
- convert unrelated OPEN strategy decisions into approved decisions.

Any future parameter default/range/step or identity-membership change still requires the relevant Owner approval, inventory/update record, ADR amendment, implementation change, and regression/parity evidence.

## 4. Reading order

For current G-22 numeric identity, use ADR-002 §8.4 and A07. For the source implementation, use `ParamHashContract.mqh` and `Inputs.mqh`. Use `parameter-inventory.md` only as the preserved baseline snapshot; consult this addendum to understand its post-A07 status.
