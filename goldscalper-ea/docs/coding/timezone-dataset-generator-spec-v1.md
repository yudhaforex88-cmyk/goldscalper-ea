# Timezone Dataset Generator Specification v1 — GoldScalper EA

**Status:** PROPOSED ENGINEERING SPECIFICATION — Owner decisions required for listed OPEN items  
**Repository:** `yudhaforex88-cmyk/goldscalper-ea`  
**Working branch:** `docs/implementation-traceability-v1`  
**Parent design:** Module Contract Reconciliation v1, Sections 11–14  
**Recorded:** 2026-12-26

> This specification elaborates the Owner-approved architecture: IANA tzdb as the upstream timezone source, a Python build/release-time generator, a compact versioned transition artifact, and offline deterministic EA runtime. It does not approve a specific tzdb release, timezone coverage, broker profile, source implementation, or runtime update mechanism. It does not change strategy, parameters, GS-PARAM-HASH-V2, CSV schema, or PR #8.

## 1. Purpose and scope

Define a reproducible build tool that transforms a pinned IANA Time Zone Database (tzdb) input into a compact dataset that MQL5 can consume without parsing the full tzdb source.

The generator is a build/release tool only. It is not imported or executed by the EA during trading-time conversion. Runtime conversion uses a previously validated, locally available dataset whose exact version is pinned in Strategy Tester fixtures.

### 1.1 In scope

- Validate and identify pinned tzdb inputs and generation configuration.
- Generate explicit UTC transition records and the offset state at the beginning of the declared coverage interval.
- Produce deterministic data and metadata artifacts.
- Validate coverage, ordering, offsets, duplicate/conflicting records, and artifact integrity.
- Provide independent golden, boundary, and property-based test requirements.
- Define release acceptance evidence.

### 1.2 Out of scope

- Selecting broker timezone mappings or deciding whether a broker uses an IANA zone versus a fixed offset.
- Discovering broker server-time behavior from broker names or current machine time.
- Choosing the initial tzdb release, timezone list, coverage dates, or update cadence.
- Implementing the MQL5 runtime loader, Broker Profile resolver, online transport, cache activation, or rollback.
- Changing any trading strategy, parameter, risk gate, session policy, or CSV schema.

## 2. Normative terms and status

The words **MUST**, **MUST NOT**, **SHOULD**, and **MAY** express specification strength.

- **MUST / MUST NOT:** mandatory for a conforming generator.
- **SHOULD / SHOULD NOT:** expected unless a documented technical reason is approved.
- **MAY:** optional behavior.

Use explicit outcomes rather than silently substituting values:
- `VALID`: all required input and output checks pass.
- `UNKNOWN`: required evidence or coverage is unavailable.
- `INVALID`: supplied data fails structural or semantic validation.
- `CONFLICT`: two sources or records disagree in a way that cannot be resolved deterministically.

The generator MUST terminate with a non-zero exit status for INVALID or CONFLICT input and MUST NOT publish a candidate artifact as successful output.

## 3. Input contract

### 3.1 Required inputs

The generator invocation MUST identify:

1. **Pinned tzdb source artifact** — an immutable release archive or an equivalently immutable, content-addressed source snapshot.
2. **Generation configuration** — a version-controlled, explicit configuration containing:
   - schema version;
   - requested IANA timezone identifiers;
   - UTC coverage start and end;
   - output precision (whole seconds for v1);
   - output location or artifact naming inputs;
   - any explicitly enabled compatibility/alias rules.
3. **Generator identity** — generator version and source revision or immutable build identifier.
4. **Build environment identity** — exact Python version and dependency lock/manifest used for the build.

The source artifact MUST be pinned by release identifier and cryptographic digest. A moving branch, unpinned package version, or implicit “latest” download MUST NOT be accepted as a reproducible input.

### 3.2 Source acquisition and offline reproducibility

- Source acquisition is a separate controlled preparation step. The generator MUST NOT silently fetch a moving upstream source.
- Once the pinned source artifact and pinned dependencies are present, generation MUST work without network access.
- The build record MUST preserve the exact source artifact digest and generation configuration digest.
- The generator MUST fail if the source artifact's identity or digest differs from the configured expected value.

### 3.3 Timezone identifier policy

- Requested identifiers MUST be valid IANA zone identifiers present in the pinned source.
- Identifiers MUST be preserved exactly as configured in output.
- Aliases or links MUST NOT be silently canonicalized, substituted, or dropped. If alias support is enabled, the mapping MUST be explicit, versioned, and tested.
- A fixed-offset broker policy is not generated from tzdb by assumption. It remains a separately validated Broker Profile policy.
- Unsupported identifiers MUST cause a clear failure; the generator MUST NOT substitute UTC or a geographically nearby zone.

### 3.4 Configuration validation

Reject configuration with:
- missing required fields;
- malformed or reversed coverage interval;
- duplicate identifiers after applying the explicitly approved identity policy;
- unsupported identifiers;
- invalid schema/version values;
- implicit defaults that change generated semantics;
- paths or values that cause output to escape the designated artifact directory.

The exact configuration file syntax and field names remain OPEN; see Section 12.

## 4. Output artifact contract

A v1 release candidate SHOULD consist of two logically separate artifacts:

1. **Transition data file** — compact UTF-8 text suitable for deterministic parsing in MQL5.
2. **Manifest file** — machine-readable metadata and integrity information describing the data file and its provenance.

The final file extension, delimiter, encoding details beyond UTF-8, and manifest serialization profile are OPEN pending Owner decision. The logical record model below is normative for v1.

### 4.1 Transition record model

Each transition record MUST contain:

| Field | Type | Meaning | Validation |
|---|---|---|---|
| `zone_id` | ASCII IANA identifier | Exact requested zone identifier | Must exist in pinned source and manifest |
| `transition_utc_epoch` | signed 64-bit integer | UTC instant at which the new offset takes effect | Strictly increasing within each zone |
| `offset_before_seconds` | signed 32-bit integer | UTC offset immediately before transition | Must match preceding period |
| `offset_after_seconds` | signed 32-bit integer | UTC offset at and after transition | Must match following period |

For each zone, the dataset MUST also provide the UTC offset in force at `coverage_start_utc`. This initial offset may be represented in a separate zone-baseline record/file or in an explicitly versioned record type. The selected physical encoding is OPEN, but omission of the baseline offset is not allowed.

Offsets MUST be represented in seconds, not rounded to whole hours or minutes. Historical offsets with second-level precision MUST be preserved when present in the pinned source.

### 4.2 Coverage semantics

- Coverage is a half-open UTC interval: `[coverage_start_utc, coverage_end_utc)`.
- The initial offset applies at `coverage_start_utc`.
- A transition at instant `T` changes the offset for UTC instants `t >= T`.
- Transition records MUST include every transition strictly after the coverage start and strictly before the coverage end. The boundary convention MUST be applied consistently.
- Every requested zone MUST have complete offset coverage throughout the declared interval.
- The generator MUST NOT extrapolate beyond declared coverage.
- Runtime conversion outside coverage MUST return an explicit unavailable/UNKNOWN result; it MUST NOT reuse the nearest known offset.

### 4.3 Manifest metadata

The manifest MUST identify at least:

- dataset schema identifier and schema version;
- dataset version (unique and immutable);
- upstream IANA tzdb release;
- upstream source artifact digest;
- generator name, version, and immutable source/build identifier;
- exact Python version;
- dependency lock/manifest digest;
- generation configuration digest;
- generation timestamp in UTC;
- sorted list of included timezone identifiers;
- UTC coverage start and end;
- offset unit and timestamp unit;
- transition record count and per-zone record counts;
- transition data file name, byte length, and cryptographic digest;
- manifest canonicalization/serialization profile;
- provenance and build reference.

The generation timestamp is provenance metadata and MUST NOT influence the transition data bytes. If it changes between runs, the transition data file MUST remain byte-identical for identical semantic inputs.

## 5. Determinism and canonical output

For identical:
- pinned tzdb source bytes;
- generation configuration bytes/semantics;
- generator version/source revision;
- Python version;
- dependency set; and
- canonicalization rules,

the generator MUST produce byte-identical transition data and byte-identical deterministic manifest fields.

To achieve this:
- Sort timezone identifiers by a documented bytewise ordering.
- Sort transitions by `zone_id`, then ascending UTC epoch.
- Use a single documented integer representation and no locale-sensitive formatting.
- Use UTF-8 and fixed newline rules.
- Prohibit machine-local timezone, locale, filesystem enumeration order, wall-clock time, and network responses from affecting transition data.
- Exclude nondeterministic fields (for example, generation timestamp) from the deterministic data digest inputs, or place them in a separately identified provenance envelope.
- Do not include absolute build-machine paths in released artifacts.

A reproducibility check MUST run generation twice in clean output directories from the same pinned inputs and compare the resulting deterministic artifact bytes and digests.

## 6. Validation requirements

### 6.1 Input integrity

The generator MUST verify:
- source artifact digest against the configured expected digest;
- source release identity against the expected release;
- configuration validity and digest;
- Python/dependency environment against the declared lock;
- requested zone availability in the pinned source.

### 6.2 Transition semantics

For every zone:
- baseline offset MUST be defined at coverage start;
- transition instants MUST be strictly increasing;
- each transition's `offset_before_seconds` MUST equal the offset active immediately before that transition;
- each transition's `offset_after_seconds` MUST become the active offset at that instant;
- duplicate instants MUST be rejected;
- duplicate identical records MUST be rejected or normalized only by an explicit deterministic rule; they MUST NOT silently survive;
- conflicting records for the same zone/instant MUST fail;
- transitions MUST lie within the declared coverage boundary;
- offsets and transition values MUST fit the declared integer representation;
- no transition may be fabricated to fill a perceived gap.

The generator MUST preserve legitimate historical changes, including non-hour shifts and second-level historical offsets when represented by the source.

### 6.3 Output integrity

Before reporting success:
- parse the generated output again using an independent validation path;
- verify counts, ordering, coverage, and all semantic invariants;
- recompute the transition data digest from final bytes;
- verify manifest references, byte length, counts, and digest;
- reject truncated, malformed, extra, or unreferenced records.

A failed validation MUST leave no artifact in the release location marked as active or successful. Temporary files MUST be isolated from the currently active runtime dataset.

### 6.4 Integrity mechanism

A cryptographic digest is mandatory for corruption detection and reproducibility. The exact digest algorithm and whether release artifacts additionally require a digital signature remain OPEN. Integrity validation MUST be completed before runtime activation under the already approved controlled synchronization/offline-cache architecture.

## 7. Python implementation constraints

- Python is the approved generator language.
- The exact Python minor/patch version is OPEN and MUST be pinned before implementation.
- Runtime dependencies SHOULD be minimized. Prefer the Python standard library where it can satisfy the source parsing and validation requirements without weakening correctness.
- Any third-party dependency MUST be pinned, have provenance recorded, and be included in the reproducible build lock.
- The generator MUST NOT depend on host-local timezone configuration.
- The generator MUST NOT require network access after pinned source and dependencies have been provisioned.
- The generator MUST expose a deterministic command-line interface with explicit input, config, and output arguments.
- The generator MUST return non-zero on validation failure and provide actionable diagnostics without dumping secrets or unrelated environment data.
- The tool MUST NOT edit EA source, strategy parameters, optimizer settings, hash definitions, CSV schema, or Owner decision records.

No generator source code is authorized by this document alone.

## 8. UTC and local-time conversion semantics

The generated dataset describes the mapping between UTC instants and zone offsets. It does not by itself prove that a broker's server timestamp is UTC or that a broker uses a particular IANA zone.

For a UTC instant `u` within coverage and the offset `o(u)` active at that instant:

`local_wall_time = u + o(u)`

For a local wall-clock value `L`, the runtime must determine all UTC candidates satisfying:

`L = u + o(u)`

The result must be classified:
- exactly one candidate: conversion may be VALID;
- no candidate: local time lies in a skipped interval; return UNKNOWN/invalid-time result;
- more than one candidate: local time lies in a repeated interval; return UNKNOWN/ambiguous result unless separately approved event evidence uniquely resolves it.

The runtime MUST NOT guess which occurrence of a repeated wall-clock time was intended. This specification does not define the MQL5 resolver implementation.

## 9. Test strategy and golden fixtures

The generator MUST be tested independently of MetaTrader and independently of the eventual MQL5 loader.

### 9.1 Golden fixture categories

The test corpus MUST include fixtures covering:

1. A zone with no offset transition within the selected test interval.
2. A conventional forward offset change producing a skipped local interval.
3. A conventional backward offset change producing a repeated local interval.
4. A non-one-hour offset change.
5. A historical offset with second-level precision, where present in the pinned tzdb release.
6. A zone with multiple transitions inside the coverage interval.
7. Coverage start exactly at a transition boundary.
8. Coverage end exactly at a transition boundary.
9. A requested unsupported zone.
10. A malformed or digest-mismatched source artifact.
11. Duplicate and conflicting transition records.
12. Insufficient source coverage or a missing baseline offset.

Golden expected outputs MUST be committed as immutable fixtures and tied to the exact tzdb release, generator version, configuration, and schema version. Updating tzdb requires a new fixture baseline or an explicit Owner-approved baseline update; it MUST NOT silently rewrite historical expected outputs.

### 9.2 Property and invariant tests

At minimum:
- UTC-to-local-to-UTC round-trip returns the original UTC instant for all sampled UTC instants inside coverage.
- Local-to-UTC returns one candidate for ordinary unambiguous local instants.
- Skipped intervals return zero candidates.
- Repeated intervals return two candidates absent disambiguating evidence.
- Offset lookup is continuous between transition boundaries and changes exactly at the transition instant.
- Every generated transition's before/after values agree with adjacent offset periods.
- Every requested zone is fully covered.
- Output ordering and canonical serialization are stable.
- Two clean builds from identical pinned inputs produce byte-identical deterministic artifacts.

Property tests MUST use deterministic seeds or record their seed and generated case set. Randomized testing MUST NOT be the only evidence for boundary correctness.

### 9.3 Cross-implementation fixtures

Before B1 can claim end-to-end timezone conversion complete, the same pinned fixtures MUST be consumed by an independent MQL5/runtime test and compared against the Python reference outputs. This is a later integration gate, not part of generator-only acceptance.

## 10. Command-line and build integration contract

The exact command syntax is OPEN, but the interface MUST explicitly accept:
- pinned source artifact location;
- expected source digest/release;
- generation configuration path;
- output directory;
- optional validation-only mode;
- optional deterministic reproducibility-check mode.

The build/release process MUST:
1. Provision pinned source and dependencies.
2. Verify source and environment identities.
3. Generate into a clean staging directory.
4. Run structural, semantic, coverage, integrity, and golden tests.
5. Run a second clean deterministic generation and compare bytes.
6. Publish only a fully validated immutable candidate artifact.
7. Record the artifact version and digest in release/test metadata.
8. Leave the currently active runtime dataset untouched until the separate runtime activation process validates and atomically activates the candidate.

No online update source, transport, credential, signature service, storage path, or activation command is selected by this specification.

## 11. Acceptance criteria

A Dataset Generator v1 implementation may be marked **GENERATOR-ACCEPTED** only when all criteria below are evidenced:

| ID | Acceptance criterion | Required evidence |
|---|---|---|
| DG-01 | Pinned source identity and digest are enforced | Positive and mismatch-rejection test logs |
| DG-02 | Configuration and requested zones are validated | Valid/invalid configuration fixtures |
| DG-03 | Baseline offset and complete coverage emitted for every zone | Per-zone coverage report and fixtures |
| DG-04 | UTC transitions preserve exact instants and before/after offsets | Golden transition fixtures and boundary tests |
| DG-05 | Duplicate, conflicting, malformed, non-monotonic and out-of-range records fail | Negative test report |
| DG-06 | Historical second-level offsets and non-hour changes are preserved where source contains them | Golden fixture evidence |
| DG-07 | Output and manifest metadata are complete and mutually consistent | Independent parse and manifest validation report |
| DG-08 | Cryptographic digest detects corruption | Deliberate mutation test |
| DG-09 | Identical pinned inputs yield byte-identical deterministic output | Two-clean-build digest comparison |
| DG-10 | No network is required after inputs/dependencies are provisioned | Offline build evidence |
| DG-11 | Golden and property tests pass with reproducible seeds | Test report and fixture inventory |
| DG-12 | Failure cannot publish or replace a validated active artifact | Staging/failure-path test |
| DG-13 | Generator does not modify EA strategy/source/parameters/CSV schema | Scope/diff audit |
| DG-14 | Exact toolchain, source, config, artifact and test versions are recorded | Reproducible build manifest |

**GENERATOR-ACCEPTED is not equivalent to B1-ACCEPTED.** B1 additionally requires runtime loader and conversion tests, Broker Profile matching, account/symbol/schedule/ownership evidence, cross-broker replay, and the required exact-SHA review and Owner gates.

## 12. Open Owner decisions and implementation-plan items

The following are intentionally unresolved. Do not infer them from this specification:

| ID | Open item | Required decision/evidence |
|---|---|---|
| DG-O01 | Exact Python version | **OWNER-APPROVED: Python 3.14.11** (2026-12-26). Exact build/platform identity remains to be recorded in the implementation plan. |
| DG-O02 | Dependency strategy | **OWNER-APPROVED: Python standard library only** for generator runtime dependencies (2026-12-26). Any external tzdb compiler/tool remains separately pinned and governed. |
| DG-O03 | tzdb baseline | **OWNER-APPROVED: IANA tzdb 2026f**, official complete distribution archive `tzdb-2026f.tar.lz` (2026-12-26). Exact archive SHA-256 and byte length must be measured from the acquired official archive and recorded in the source lock before use. |
| DG-O04 | Timezone coverage | Approve exact zone identifier list, aliases policy and UTC coverage interval |
| DG-O05 | Physical output format | Select MQL5-compatible encoding/delimiter and baseline-offset representation |
| DG-O06 | Manifest format | Select canonical JSON/other serialization and canonicalization rules |
| DG-O07 | Digest/signature policy | Select mandatory digest algorithm and whether signed releases are required |
| DG-O08 | Dataset versioning | Define immutable version naming and compatibility/upgrade rules |
| DG-O09 | Build integration | Select repository paths, command entry point, CI/release stages and artifact retention |
| DG-O10 | Golden corpus governance | Approve fixture locations, update procedure and Owner baseline authority |
| DG-O11 | Validity/expiry policy | Define how data coverage/expiry interacts with profile validity and offline cache |
| DG-O12 | Runtime packaging boundary | Define how dataset artifact is bundled, pinned by Strategy Tester and handed to the runtime loader |

These are engineering and release-governance decisions, not changes to G-01…G-30 or trading strategy.

## 13. Security, privacy, and operational safeguards

- Do not include account login identifiers, credentials, broker account secrets, or personal account data in generator inputs, fixtures, artifacts, logs, or manifests.
- Do not infer broker identity, timezone, schedule, or symbol economics from a timezone dataset.
- Do not overwrite a previously validated artifact during generation.
- Do not activate partially written or partially validated data.
- Preserve the previous validated runtime dataset for rollback under the separate cache/activation design.
- Diagnostics SHOULD identify the failing input, zone, transition instant, and validation rule without exposing sensitive environment details.
- A candidate dataset with a version or schema conflict MUST be rejected rather than silently downgraded or reinterpreted.

## 14. Governance and next gate

This document is a **PROPOSED ENGINEERING SPECIFICATION v1**.

The Owner-approved architecture remains binding:
- IANA tzdb is the primary timezone/DST source.
- Python is the build/release-time generator language.
- The EA consumes a compact, versioned transition dataset offline.
- Exact dataset versions are pinned for Strategy Tester reproducibility.
- Controlled online synchronization and offline cache behavior remain governed by Module Contract Reconciliation v1 Sections 11–14.

Before implementation:
1. Resolve the open decisions needed to freeze the v1 input/output contract and reproducible toolchain.
2. Review and accept this specification as an engineering baseline.
3. Prepare a separately scoped generator implementation plan and tests.
4. Preserve the PR #8 acceptance/merge gate and B1 implementation-plan gate. This document does not satisfy or bypass either gate.

**No MQL5 source implementation is authorized by this document. No strategy, parameter, optimizer, hash, or CSV schema change is authorized. PR #8 is untouched.**


## 15. Owner-approved toolchain baseline — DG-O01 / DG-O02

**Status:** OWNER-APPROVED BASELINE  
**Recorded:** 2026-12-26

### 15.1 DG-O01 — Python interpreter

**Owner-approved baseline:** Python **3.14.11** for the v1 generator.

Required controls:
- Pin the complete interpreter version (3.14.11), not a floating `3.14` or `latest` selector.
- Record interpreter build/platform identity in the build manifest.
- Upgrade only through an explicit toolchain change with full golden, property, determinism and offline-build regression tests.
- Do not automatically change the pinned interpreter when a new patch release appears.

### 15.2 DG-O02 — Python dependencies

**Owner-approved baseline:** Python standard library only for generator runtime dependencies in v1.

Required controls:
- No third-party Python package may be required to execute the generator.
- The generator must not use host-local timezone data or locale-dependent behavior.
- Build inputs and external compiler/tooling, if any, must still be separately pinned and recorded; “stdlib only” does not make those external inputs disappear.
- Any later proposal to add a Python package must document why the standard library is insufficient, pin the exact package and transitive dependency set, and pass offline/reproducibility tests.

**Important technical constraint:** Python's public `zoneinfo` API supports timezone conversion but does not expose a public API for enumerating the complete transition table. The stdlib-only decision therefore does not itself settle the TZif extraction design. Before implementation, the generator design must explicitly choose and test one of:
1. a narrowly scoped, reviewed TZif parser implemented with the standard library; or
2. a separately pinned tzdb compilation step/tool whose output is consumed by the Python generator.

No private CPython `zoneinfo` internals may be treated as a stable public contract.

### 15.3 Formal Owner decision record

**Decision date:** 2026-12-26  
**Authority:** Project Owner  
**DG-O01:** **APPROVED** — Python 3.14.11 is the exact v1 generator interpreter baseline.  
**DG-O02:** **APPROVED** — Python standard library only for generator runtime dependencies.  
**Owner note:** No additional note supplied.

These decisions settle only the interpreter/dependency baseline. They do not select the tzdb release, timezone coverage, output encoding, manifest serialization, integrity/signature policy, or authorize generator implementation. A separately pinned external tzdb source/compiler artifact, if required by the eventual extraction design, remains subject to its own specification and reproducibility controls.

**Implementation constraint:** Do not rely on private CPython `zoneinfo` internals. The TZif extraction method must be designed and reviewed before generator coding begins.

## 16. Owner-approved tzdb baseline — DG-O03

**Status:** OWNER-APPROVED BASELINE  
**Recorded:** 2026-12-26

### 16.1 Recommendation

Select **IANA tzdb release 2026f** as the initial v1 upstream baseline, using the official complete distribution archive:

- Release: `2026f`
- Official archive: `tzdb-2026f.tar.lz`
- Official release page: https://www.iana.org/time-zones/releases/2026f
- Release date: 2026-10-27

IANA's release index identifies 2026f as the latest published release on the decision date. The release includes changes to future rules for Cuba and historical data corrections for Brazil, among other updates. The selected release is a versioned snapshot, not a floating `latest` alias.

### 16.2 Why the complete distribution

Prefer the complete `tzdb-2026f.tar.lz` distribution over a moving development branch or an operating-system timezone package because it provides a single release archive containing the source data, reference code and extras. This keeps the source baseline explicit and allows any later decision to use the bundled `zic` compiler to be separately pinned and audited. Choosing the complete archive does **not** yet approve `zic` as the extraction/compilation method.

### 16.3 Integrity and reproducibility condition

The IANA release page identifies the downloadable archive but does not publish a checksum in the release listing. Therefore:

1. Acquire the exact archive from the official IANA release URL over HTTPS.
2. Compute SHA-256 locally from the downloaded bytes.
3. Record the computed digest, byte length, retrieval URL, retrieval date, and release identity in a committed source-lock record.
4. Verify the archive's internal `version` file identifies `2026f`.
5. Preserve the exact archive as an immutable build input; do not redownload or replace it under the same lock identity.
6. Reject any build whose archive digest or internal release identity differs.

**No archive digest is asserted in this specification.** The digest must be measured from the exact acquired bytes; it must not be guessed or copied from an unrelated mirror.

### 16.4 Scope and unresolved items

The Owner approval selects the upstream tzdb release and official archive family only. It would not approve:
- timezone identifier coverage or alias policy (DG-O04);
- UTC coverage interval;
- use of `zic` versus a standard-library TZif parser;
- TZif version/compatibility policy;
- output schema, encoding, or manifest serialization;
- digest/signature algorithm policy beyond the SHA-256 source-lock recommendation;
- generator implementation or runtime integration.

The source archive and any compiler derived from it remain separate, explicitly identified build inputs. The Python generator runtime remains Python 3.14.11 with standard-library-only dependencies under the Owner-approved DG-O01/DG-O02 baseline.

### 16.5 Formal Owner decision record

**Decision date:** 2026-12-26  
**Authority:** Project Owner  
**DG-O03:** **APPROVED** — IANA tzdb release 2026f, official complete distribution archive `tzdb-2026f.tar.lz`.  
**Owner note:** Tidak ada.

The Owner approval selects the upstream release and archive family only. It does not approve timezone identifier coverage, alias policy, UTC coverage interval, TZif extraction method, output schema/encoding, manifest serialization, digest/signature policy, generator implementation, or runtime integration.

**Integrity gate remains mandatory:** no SHA-256 value is recorded or assumed until the exact official archive bytes are acquired and hashed. The measured digest and byte length must be committed in the source-lock record and verified against the archive's internal `version` file before any build consumes it. No generator implementation is authorized by this decision.
