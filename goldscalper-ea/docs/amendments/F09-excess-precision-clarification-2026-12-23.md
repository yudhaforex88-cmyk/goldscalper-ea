# F-09 — Excess Precision Clarification

**Status:** PROPOSED — awaiting explicit Project Owner decision.  
**Source finding:** PR #7 independent audit, F-06; original disposition in PR #6 remediation record.  
**Scope:** .set parser/canonicalization semantics only. No change to strategy defaults, parameter ranges/steps, scales, hash payload, or one-ULP tolerance.

## 1. Implemented behavior versus normative disposition

At PR #6 implementation HEAD 7b38969dd938c597e919f9f4e67df614efb5190f1c28acb748c30fbfa19ac05d, the Python parser implements:

- strict ASCII grammar for integer and decimal tokens;
- rejection of underscores, Unicode digits/separators, and surrounding whitespace;
- signed 32-bit bounds for optimized integer inputs;
- Decimal parsing, conversion to IEEE-754 binary64, scaling, and one-ULP validation for optimized double inputs.

These are source implementation facts. They do not, by themselves, change the disposition of F-09 to Approved or Incorporated.

## 2. Proposed clarification

For an optimized double .set value, “excess precision” should be assessed after strict token parsing and conversion to IEEE-754 binary64, followed by multiplication by the approved parameter scale. The canonicalization rule then compares the scaled binary64 value with the nearest integer using the existing maximum one-ULP bit-distance rule.

The number of decimal digits in the original token is not itself the acceptance criterion. A token is accepted or rejected by the existing parser grammar, finite-value checks, scale, representability, and one-ULP rule. The existing strict ASCII grammar and MQL5 signed-int32 bounds remain separately enforced for integer inputs.

## 3. Owner decision required

Choose one disposition before this clarification is treated as normative:

1. **Approve:** incorporate the proposed wording into ADR-002 §8.4 and update the ADR amendment history; mark F-09 Approved/Incorporated only after that change is committed.
2. **Reject or revise:** keep F-09 Proposed and record the Owner's replacement wording or reason for rejection before changing implementation or documentation.

Until an explicit decision is recorded, this file is a proposal only. The PR #6 source implementation must not be represented as proof that F-09 has received normative approval.
