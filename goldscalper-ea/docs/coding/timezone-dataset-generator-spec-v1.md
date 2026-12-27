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

The DG-O05 Owner-approved physical transition-data format is specified in Section 18. The manifest serialization profile remains OPEN under DG-O06. The logical record model below is normative for v1.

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
| DG-O04 | Timezone coverage | **OWNER-APPROVED** (2026-12-26): all named IANA Zone/Link identifiers from tzdb 2026f default build inputs, excluding `Factory`; explicit versioned Link alias-to-target map; UTC coverage `[1970-01-01T00:00:00Z, 2051-01-01T00:00:00Z)`. |
| DG-O05 | Physical output format | **OWNER-APPROVED:** one UTF-8 (ASCII-only byte subset), no-BOM, semicolon-delimited CSV data file with CRLF records; typed `Z` baseline, `L` alias, and `T` transition records; baseline offsets stored as signed integer seconds. Apply this as the common format baseline, while each broker's validated profile and observed server-time behavior remain separately configured and validated. |
| DG-O06 | Manifest format | **OWNER-APPROVED:** separate UTF-8 ASCII-subset, no-BOM, semicolon-delimited CRLF manifest; fixed `V`, `M`, `Z`, and `L` record types; fixed metadata-key order, sorted zone/alias inventory, strict lexical rules, and canonical byte representation as specified in Section 19. |
| DG-O07 | Digest/signature policy | **OWNER-APPROVED:** SHA-256 mandatory for source/config/data integrity; detached Ed25519 signature mandatory over exact canonical manifest bytes for bundled and synchronized releases; pinned trusted public-key registry, explicit key IDs and fail-closed verification as specified in Section 20. |
| DG-O08 | Dataset versioning | **OWNER-APPROVED:** immutable dataset IDs, version-scoped artifact directories, schema compatibility, Broker Profile/Strategy Tester pinning, and atomic activation/eligible rollback policy in Section 21. |
| DG-O09 | Build integration | **OWNER-APPROVED** (2026-12-26): repository paths, stable CLI entry point, isolated Python 3.14.11 CI validation, manually authorized release-validation/publication boundary, and immutable artifact/CI evidence retention as specified in Section 22. |
| DG-O10 | Golden corpus governance | **OWNER-APPROVED** (2026-12-26): adopt the complete golden corpus taxonomy, independent expected-result provenance, immutable baseline/update controls, CI controls, Owner authority, and acceptance evidence in Section 23. |
| DG-O11 | Validity/expiry policy | **OWNER-APPROVED** (2026-12-26): adopt the complete dataset/Profile validity separation, no automatic dataset wall-clock expiry, explicit Profile validity intervals, trusted-UTC evidence requirements, offline last-known-good/revocation controls, fail-closed exposure handling, recovery sequence, and acceptance evidence in Section 24. |
| DG-O12 | Runtime packaging boundary | **OWNER-APPROVED** (2026-12-26): adopt the immutable three-file directory package, exact-version Strategy Tester pinning, explicit runtime-loader handoff, package isolation, pre-use validation, and the implementation boundary in Section 25 |
| DG-O13 | Runtime loader contract | **OWNER-APPROVED** (2026-12-26): adopt the MQL5 loader/conversion boundary, explicit caller pin, typed status taxonomy, validation sequence, immutable handle lifecycle, strict parser/lookup semantics, diagnostics, and platform-proof gates in Section 26. Approval does not authorize implementation or a verifier component. |
| DG-O14 | Trusted UTC provider contract | **OWNER-APPROVED** (2026-12-26): adopt explicit provider/source identity, immutable UTC snapshots, precision and uncertainty evidence, monotonic freshness/discontinuity validation, source-conflict handling, conservative Profile/dataset/schedule boundary checks, offline/recovery rules, typed diagnostics, fail-closed behavior, and acceptance gates in Section 27. Approval does not select a production provider or authorize runtime implementation, network transport, or new dependencies. |
| DG-O15 | Trusted UTC source and provider architecture | **OWNER-APPROVED** (2026-12-26): adopt the layered Trusted UTC Authority → replaceable Provider Adapter → Validation Engine → immutable Snapshot → GoldScalper Time Context → Trading Gate architecture; keep provider acquisition separate from order authorization; require explicit source selection, monotonic continuity, trust-boundary controls, broker-agnostic Profile mapping, and the acceptance gates in Section 28. Approval does not select a production provider/transport or authorize runtime implementation, deployment, or new dependencies. |
| DG-O16 | Trusted UTC quantitative validity thresholds and measurement protocol | **OWNER-APPROVED** (2026-12-26): adopt a measurable, evidence-based threshold model for sample age, UTC uncertainty, source disagreement, holdover drift, offline age, and monotonic continuity; define conservative uncertainty budgeting, status classification, boundary testing, and fail-closed behavior in Section 29. Approval does not assign speculative numeric limits, select a provider, or authorize runtime implementation. |
| DG-O17 | Monotonic clock source, identity and continuity contract | **OWNER-APPROVED** (2026-12-26): adopt the provider-agnostic monotonic-clock adapter contract, explicit source/epoch identity, lifecycle and continuity validation, reset/rollback/wrap/overflow handling, no wall-clock/broker-time fallback, and platform evidence gates in Section 30. Owner note: retain design-level detail, but prefer the simplest implementation that demonstrably satisfies the contract. Approval does not select a production clock source or authorize implementation. |
| DG-O18 | Pinned TZif compilation and extraction pipeline | **OWNER-APPROVED** (2026-12-26): select Candidate A — compile the pinned IANA tzdb 2026f source with a separately pinned `zic` build-time compiler, then extract and validate TZif output using a narrowly scoped Python standard-library parser. Pin compiler/source/toolchain/configuration and binary identity; enforce full DG-O04 coverage, recurring-rule expansion, alias integrity, TZif structural/semantic validation, independent golden tests, deterministic canonical output, and fail-closed behavior in Section 31. Approval establishes method only; it does not authorize generator implementation, dataset release, runtime integration, or EA/strategy changes. |
| DG-O19 | zic build provenance and reproducibility evidence plan | **OWNER-APPROVED** (2026-12-26): adopt the DG-O19 provenance chain, controlled-input inventory, evidence bundle, digest verification, compiler qualification, and acceptance controls in Section 32, with **P1 same-environment repeatability as the required reproducibility target**. Build A and Build B use the same pinned inputs and materially identical environment but separate clean work/output directories; Audit Chat may independently review/recompute retained evidence but must not claim an independent rebuild. P2 independent rebuild and P3 byte-identical binary reproducibility are optional future enhancements, not current acceptance blockers. Approval is plan-only and does not authorize compiler acquisition/build/installation, generator/parser/build-script/CI implementation, dataset release, runtime integration, or EA/strategy changes. |
| DG-O20 | zic source identity and release pinning policy | **OWNER-APPROVED** (2026-12-26): select Candidate A — official IANA tzcode2026f.tar.gz as the source distribution for building zic, paired with the DG-O03-approved tzdb-2026f.tar.lz data/source archive. Adopt the source identity, signature/checksum evidence, separate archive identities, and qualification controls in Section 33. Approval is policy-only; no archive acquisition, signing-key deployment, compiler build, toolchain/build-command selection, implementation, dataset release, runtime integration, or EA/strategy changes are authorized. Owner note: Tidak ada. |
| DG-O21 | IANA release-signing key trust and source-archive signature verification policy | **OWNER-APPROVED** (2026-12-26): adopt Candidate A — independently corroborated full-fingerprint pinning through two independent channels, explicit Project Owner acceptance before trust, a dedicated isolated verification keyring, mandatory detached OpenPGP signature verification plus published SHA-512 checksum verification for the DG-O20-pinned versioned IANA source archives, and fail-closed key lifecycle/failure handling as specified in Section 34. Approval is policy-only; no fingerprint/key selection or deployment, archive acquisition, verification execution, compiler build, implementation, dataset release, runtime integration, or EA/strategy changes are authorized. Owner note: Tidak ada. |
| DG-O22 | Bootstrap toolchain and build environment policy | **OWNER-APPROVED** (2026-12-26): adopt Candidate A — minimal immutable Linux OCI build image; distribution-authenticated, version-pinned bootstrap packages and material toolchain inventory; unprivileged, offline controlled build; no host/system compiler or timezone fallback; and P1 same-environment repeatability under DG-O19. Exact distribution release, image digest, package/compiler versions, architecture, commands and flags remain unselected. Approval is policy-only; no image/package/compiler acquisition or installation, toolchain pinning, zic build, implementation, dataset release, runtime integration, or EA/strategy changes are authorized. Owner note: Tidak ada. |
| DG-O23 | Exact toolchain version and compatibility matrix | **OWNER-APPROVED** (2026-12-26): adopt Candidate A — Debian 13.8 (Trixie) minimal official OCI image, native Linux `amd64`/x86_64 GNU target, GCC `14.2.0-19`, Binutils `2.44-3`, GNU Make `4.4.1-2`, and `libc6-dev` `2.41-12+deb13u6` as the proposed candidate baseline under Section 36. Immutable OCI image/index and platform digests, package snapshot, direct/transitive package digests and closure, container runtime version, exact build commands/flags, and actual compatibility/build evidence remain outstanding and require separately authorized evidence work. Approval selects the candidate baseline only; no acquisition, provisioning, installation, toolchain execution, `zic` build, implementation, dataset release, runtime integration, or EA/strategy changes are authorized. Owner note: Tidak ada.
| DG-O24 | Immutable OCI image, Debian package snapshot and dependency-closure evidence plan | **OWNER-APPROVED** (2026-12-26): adopt the complete evidence plan and DG24-G01 through DG24-G12 in Section 37, covering OCI publisher/reference/index and `linux/amd64` manifest identity; immutable Debian snapshot and signed archive metadata trust; exact direct/transitive package closure with package identities, architectures and SHA-256 digests; separated trust domains; immutable evidence bundle; and fail-closed handling. Approval is plan-only; no registry/repository access, download, key import/trust, package resolution/acquisition, installation, provisioning, build execution, implementation, dataset release, runtime integration, or EA/strategy changes are authorized. Owner note: Tidak ada.
| DG-O26A | Debian archive trust bootstrap policy | **OWNER-APPROVED — Candidate A** (2026-12-27): adopt Sections 39.1–39.10, including independently corroborated full-fingerprint pinning through at least two demonstrably independent channels, explicit Owner acceptance of exact fingerprint(s) and Debian archive role, dedicated project-scoped verification keyring, no ambient/global trust fallback, fail-closed key lifecycle and repository-signature verification. Policy approval only: it does not identify or accept an actual key fingerprint, authorize external access or trust-material retrieval, key import/keyring creation, repository signature verification, ERA-01, package resolution/acquisition, provisioning, installation, build execution, implementation, dataset release, runtime integration, or EA/strategy changes. Current state remains no accepted Debian archive fingerprint and no dedicated keyring. Owner statement: Setuju rekomendasi DG-O26A — Candidate A. |
| DG-O26B | Debian trust fingerprint evidence acquisition authorization | **OWNER-APPROVED — bounded evidence acquisition only** (2026-12-27): authorize retrieval and inspection of public Debian Trixie archive-key candidate material and fingerprint/provenance records only from the exact allowlisted sources in Section 40. No fingerprint is accepted as trusted; no key import, keyring creation, trust-store modification, repository-signature verification, OCI/Debian repository metadata or package access, dependency resolution, package acquisition, provisioning, installation, container/toolchain execution, `zic` build, Build A/Build B, implementation, dataset release, runtime integration, or EA/strategy changes are authorized. Any source not explicitly allowlisted, redirect, or scope expansion is prohibited. Owner statement: “Baik setuju gunakan DG-O26B — Debian Trust Fingerprint Evidence Acquisition Authorization.”
| DG-O25 | Evidence execution authorization and acquisition procedure | **OWNER-APPROVED** (2026-12-26): adopt the complete staged procedure in Section 38, including separate procedure approval and per-run Evidence Run Authorization (ERA), mandatory exact-scope allowlist, evidence custody, trust-domain separation, stop conditions, and explicit prohibition of provisioning/install/container/compiler/`zic`/Build A/Build B/implementation/runtime/EA/strategy activity. Approval is procedure-only and does not create an ERA or authorize any external access, key/trust action, metadata/artifact retrieval, package resolution/acquisition, verification execution, provisioning, installation, container/toolchain execution, `zic` build, Build A/Build B, implementation, dataset release, runtime integration, or EA/strategy changes. Owner note: Tidak ada.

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


## 17. Owner-approved timezone identifier and UTC coverage baseline — DG-O04

**Status:** OWNER-APPROVED BASELINE  
**Recorded:** 2026-12-26

### 17.1 Supported IANA identifier set

**Owner-approved rule:** Include every named IANA `Zone` and `Link` identifier supplied by the standard/default build inputs of the pinned tzdb 2026f complete distribution. Do not limit the dataset to `zone1970.tab` alone: IANA describes that file as an exhaustive geographic-name list but also explicitly as a subset of the timezone data. The tzdb `backward` source provides compatibility links; the `etcetera` source provides names including `Etc/UTC` and fixed-offset `Etc/GMT...` identifiers.

The release-time generator must derive the exact identifier inventory from the pinned 2026f source inputs and write the sorted result into the generation configuration and manifest. No hand-maintained guessed list of broker jurisdictions is required.

**Include:**
- All named `Zone` identifiers from the standard/default tzdb build input set.
- All named `Link` identifiers included by the standard/default build, including compatibility names from `backward`.
- `Etc/UTC` and the named `Etc/GMT...` fixed-offset identifiers defined by the pinned release.
- Any other named zone/link present in the default build inputs, provided it has a valid, deterministic offset definition over the declared coverage.

**Exclude:**
- `Factory`, because it is an unknown-time placeholder rather than a usable geographic or fixed-offset timezone.
- POSIX TZ rule strings, abbreviations such as `EST`/ `CET` when not defined as a named IANA Zone/Link in the pinned source, arbitrary numeric offsets, and operating-system-specific identifiers not present in tzdb 2026f.
- The optional `backzone` historical compilation data for this v1 coverage baseline, which begins in 1970. If later requirements demand pre-1970 historical fidelity, that is a separate coverage/source-policy decision and requires a new dataset version.

This recommendation deliberately favors cross-broker identifier compatibility over a small handpicked set. It does **not** imply that every broker uses an IANA timezone or that a broker's server clock has been validated against any included identifier.

### 17.2 Alias and Link policy

- Preserve every configured identifier exactly as requested by the Broker Profile.
- For every tzdb `Link`, emit an explicit alias record containing the alias identifier and its target identifier as resolved from the pinned 2026f source.
- Alias records must be sorted, unique, versioned with the dataset, included in the manifest digest scope, and validated for cycles, missing targets, conflicting definitions, and chains that do not resolve to exactly one Zone.
- Resolve aliases deterministically to the terminal target for transition lookup, while retaining the original configured identifier in profile provenance and diagnostics.
- Do not silently replace an unsupported or removed identifier with a similarly named zone. A profile identifier absent from the pinned dataset returns UNKNOWN/unsupported and blocks dependent new exposure and pending fills.
- Do not treat abbreviations, Windows timezone IDs, CLDR mappings, broker labels, or operating-system names as IANA aliases unless a separate explicit, versioned mapping policy is approved.
- An alias mapping change in a later tzdb release creates a new immutable dataset version; it must not mutate a previously pinned Strategy Tester fixture.

### 17.3 UTC coverage interval

**Owner-approved interval:** Use the half-open UTC interval:

`[1970-01-01T00:00:00Z, 2051-01-01T00:00:00Z)`

Rationale:
- The 1970 start provides broad historical coverage for MT5 backtests and aligns with the post-1970 geographic equivalence convention used by `zone1970.tab`, without claiming complete pre-1970 local-mean-time history.
- The end at 2051 provides a 25-year forward horizon from the 2026 baseline, sufficient for planned deterministic test fixtures while avoiding an unbounded extrapolation promise.
- The interval is explicit and immutable for a dataset version. A later extension or changed start requires a new dataset version and updated fixtures.

Coverage rules:
- Every included Zone target must have a valid baseline offset at the exact start instant and complete offset coverage through the end-exclusive boundary.
- The generator must expand recurring future rules as needed to cover the full interval; it must not stop at a compiler's 32-bit timestamp boundary or assume that the last explicit transition is the final transition.
- The build must reject any zone for which the selected extraction/compiler path cannot prove full coverage through 2051.
- Runtime timestamps before 1970-01-01T00:00:00Z or at/after 2051-01-01T00:00:00Z return UNKNOWN/out-of-coverage. No nearest-offset fallback or silent extrapolation is allowed.
- Future legal changes are handled by a later pinned tzdb release and a new immutable dataset version. Previously pinned Strategy Tester artifacts remain unchanged.

### 17.4 Fixed-offset broker profiles

The IANA dataset does not replace the separately approved Broker Profile policy:
- A broker profile may explicitly declare a validated fixed-offset policy where that is the observed broker behavior.
- Fixed offsets must not be inferred from a broker name, server label, current offset, or a nearby IANA zone.
- A fixed-offset profile must carry its own validity period, provenance, and validation evidence. It is not an alias to an IANA zone unless the source explicitly defines that Link.
- If a broker's historical offset/DST behavior is unknown or cannot be uniquely resolved, dependent time conversion remains UNKNOWN.

### 17.5 Acceptance evidence required for DG-O04

Before DG-O04 can be marked accepted:
1. Generate the exact sorted Zone/Link identifier inventory from the pinned tzdb 2026f archive and review it against the source files used by the default build.
2. Verify `Factory` and all excluded non-zone identifiers are absent.
3. Verify every Link resolves to exactly one included Zone and preserve the explicit alias map.
4. Verify `Etc/UTC` and all included `Etc/GMT...` definitions.
5. Verify baseline offsets and complete transitions at the start, end, and representative interior instants for every zone.
6. Include tests for removed/unknown IDs, alias chains, alias cycles, duplicate aliases, missing targets, and changed alias targets between dataset versions.
7. Include tests proving out-of-coverage timestamps fail closed.
8. Record exact zone count, alias count, source file inventory, coverage interval, and source digest in the generation manifest.

### 17.6 Formal Owner decision record

**Decision date:** 2026-12-26  
**Authority:** Project Owner  
**DG-O04:** **APPROVED** — include all named IANA Zone and Link identifiers from the tzdb 2026f default build inputs, excluding `Factory`; preserve Link aliases using an explicit, versioned alias-to-target map; set UTC coverage to `[1970-01-01T00:00:00Z, 2051-01-01T00:00:00Z)`.  
**Owner note:** Tidak ada.

The approval is limited to identifier scope, alias policy and UTC coverage interval. The exact generated inventory/counts, alias map and coverage evidence must still be produced and validated from the pinned tzdb 2026f source artifact. It does not approve the TZif extraction/compiler method, physical output encoding, manifest serialization, digest/signature policy, generator implementation, or runtime integration.

No generator or MQL5 implementation is authorized by this decision.

## 18. Owner-approved physical transition-data format — DG-O05

**Status:** OWNER-APPROVED FORMAT BASELINE  
**Recorded:** 2026-12-26

### 18.1 Approved format summary

Use one canonical, line-oriented, semicolon-delimited CSV file for all timezone baseline, alias, and transition records. Keep the manifest as a separate artifact; its serialization is DG-O06 and is not settled here.

Approved data filename pattern: `timezone-transitions-v1.csv` (final path and dataset-version naming remain DG-O08/DG-O09).

### 18.2 Encoding and lexical rules

- Encoding: UTF-8, restricted to the ASCII byte subset for v1.
- BOM: prohibited.
- Field delimiter: semicolon (`;`).
- Record terminator: CRLF (`\r\n`) on every record, including the final record.
- Blank records, comment lines, quoted fields, embedded delimiters, embedded newlines, and trailing extra fields are prohibited.
- No whitespace is permitted before or after fields.
- All identifiers must be valid ASCII IANA identifiers from the pinned tzdb 2026f inventory; the format must not rely on locale-dependent text.
- Numeric fields use canonical base-10 integer notation: no leading plus sign, no leading zeroes except the value zero itself, and a minus sign only for negative values.
- File records are sorted deterministically as defined in Section 18.4.

ASCII-only UTF-8 is intentional: timezone identifiers and all record syntax are ASCII. It avoids Unicode normalization and locale issues while remaining valid UTF-8.

### 18.3 Record types and field layouts

The file contains exactly three record types. The first field is a one-character record discriminator.

| Record | Exact field count | Layout | Meaning |
|---|---:|---|---|
| `Z` | 3 | `Z;zone_id;baseline_offset_seconds` | Offset active at `coverage_start_utc` for a canonical Zone target |
| `L` | 3 | `L;alias_id;target_zone_id` | Explicit tzdb Link alias to its resolved terminal Zone target |
| `T` | 5 | `T;zone_id;transition_utc_epoch;offset_before_seconds;offset_after_seconds` | UTC transition and its before/after offsets |

Illustrative syntax only (values are not an approved or generated inventory):
```text
Z;Etc/UTC;0
Z;Europe/London;3600
L;GB;Europe/London
T;Europe/London;1792890000;3600;0
```

Rules:
- Exactly one `Z` record MUST exist for every canonical Zone target included in the dataset.
- Every `Z` baseline offset is a signed 32-bit integer number of seconds and applies at the exact coverage start instant.
- Exactly one `L` record MUST exist for every included Link alias. Each target must resolve to exactly one canonical Zone target; aliases must not receive duplicate transition series.
- Every `T` record references a canonical Zone target and contains a signed 64-bit UTC Unix epoch in whole seconds plus signed 32-bit before/after offsets in seconds.
- A transition at epoch `T` applies the after-offset at and after that instant.
- No explicit header row is used. The record discriminator and schema version in the separately validated manifest identify the format. Unknown record discriminators fail closed.
- The file contains no broker-specific fixed-offset profile records. Those remain in the separately governed Broker Profile data.

### 18.4 Canonical record order

Records MUST be emitted in these contiguous groups:
1. All `Z` records, sorted by `zone_id` in ascending bytewise ASCII order.
2. All `L` records, sorted by `alias_id` in ascending bytewise ASCII order.
3. All `T` records, sorted first by `zone_id` in ascending bytewise ASCII order, then by `transition_utc_epoch` ascending.

Duplicate baseline records, duplicate aliases, duplicate zone/epoch transitions, out-of-order records, or a record group appearing after a later group MUST be rejected by independent validation and the runtime loader.

### 18.5 MQL5 reader compatibility

The format is designed for the documented MQL5 CSV file APIs:
- Open with `FileOpen(filename, FILE_READ|FILE_CSV|FILE_ANSI, ';', CP_UTF8)`.
- Read individual fields with `FileReadString`.
- Validate record boundaries and exact field counts using `FileIsLineEnding` and `FileIsEnding`.
- Parse numeric fields with strict lexical validation before converting to MQL5 `long` (epoch) or `int` (offset).
- Do not rely on permissive numeric conversion to accept malformed values, extra whitespace, overflow, or partial numbers.
- Reject BOM, unsupported encoding, invalid UTF-8/ASCII bytes, unexpected line endings, truncated final records, blank lines, and any unexpected fields.

The MQL5 documentation states that `FileOpen` supports CSV mode, a caller-selected delimiter and code page; `FileReadString` reads through the next delimiter or line end; and `FileIsLineEnding`/`FileIsEnding` expose record/file boundaries. The exact reader behavior still requires executable fixture tests on the supported MetaTrader 5 build before runtime acceptance.

### 18.6 Baseline offset representation

The baseline is a `Z` record with offset seconds active at `coverage_start_utc`. It is not represented as a synthetic transition at the coverage start.

This ensures:
- a deterministic starting offset for every canonical Zone target;
- transitions are strictly later than coverage start as already required in Section 4.2;
- no ambiguity about whether a transition at the coverage start should be applied before or after the baseline;
- second-level historical offsets remain representable even though this v1 coverage begins in 1970.

### 18.7 Integrity and parsing boundary

- The exact data-file bytes, including CRLF terminators, are the bytes whose length and digest are recorded in the manifest.
- No newline conversion, re-encoding, whitespace normalization, or line-ending rewrite is allowed after digest calculation.
- The runtime must validate the manifest and data-file integrity before using parsed records.
- The runtime must reject malformed or partially loaded datasets; it must not use a partially parsed zone table.
- DG-O07 will settle the digest algorithm/signature policy. This proposal does not decide whether release signatures are required.
- DG-O06 will settle the manifest's physical serialization and canonicalization.

### 18.8 Acceptance evidence required for DG-O05

Before DG-O05 can be marked accepted:
1. Commit golden files demonstrating all three record types and canonical ordering.
2. Verify exact field counts and CRLF handling, including the final record terminator.
3. Verify MQL5 UTF-8 CSV opening and token reads using the exact delimiter/codepage flags.
4. Test `FileIsLineEnding` and `FileIsEnding` behavior against valid, truncated, blank-line, and extra-field fixtures on the supported MT5 build.
5. Test signed integer boundaries, overflow, leading zeros, plus signs, negative offsets, and epoch parsing.
6. Test duplicate/out-of-order baselines, aliases and transitions.
7. Compare Python generator output bytes with the MQL5 reader's parsed semantic records.
8. Verify the digest is computed over the exact final file bytes without newline conversion.

### 18.9 Formal Owner decision record

**Decision date:** 2026-12-26  
**Authority:** Project Owner  
**DG-O05:** **APPROVED** — adopt the complete physical transition-data format in Sections 18.1–18.8: UTF-8 restricted to the ASCII byte subset with no BOM; semicolon delimiter; CRLF record terminators on every record; typed `Z`, `L`, and `T` records with the exact field layouts; canonical record ordering; baseline offset as signed integer seconds in a `Z` record; and strict MQL5 CSV parsing with fail-closed validation.  
**Owner note:** “Ya ini sebagai dasar, akan disesuaikan pada setiap broker.”

**Broker-specific application constraint:** This format is the common dataset/serialization baseline, not a declaration that all brokers share one timezone, UTC offset, DST regime, server-time convention, or trading schedule. Each broker must have its own validated Broker Profile or explicit validated fixed-offset policy, with broker-specific identity matching, provenance, validity, and observed server-time behavior. Any broker-specific difference must be represented in the governed profile/configuration layer; it must not silently alter the canonical `Z`, `L`, and `T` file syntax or cause an inferred timezone mapping. If a broker cannot be mapped uniquely and validated, dependent time conversion remains UNKNOWN and dependent new exposure/pending fills remain fail-closed.

The Owner approval settles the physical transition-data encoding and record structure only. Acceptance evidence in Section 18.8 remains mandatory before implementation/runtime acceptance. DG-O06 manifest serialization and DG-O07 digest/signature policy remain OPEN. This approval does not authorize generator or MQL5 implementation, nor does it approve any particular broker profile, timezone mapping, symbol mapping, schedule, or runtime integration.

## 19. Owner-approved manifest serialization and canonicalization — DG-O06

**Status:** OWNER-APPROVED MANIFEST FORMAT BASELINE  
**Recorded:** 2026-12-26

### 19.1 Approved format summary

Use one separate, canonical, line-oriented manifest file named `timezone-manifest-v1.csv`. The manifest describes and validates the associated transition-data file defined by DG-O05. It does not contain the transition series themselves.

Use the same conservative physical text rules as the DG-O05 data file: UTF-8 restricted to the ASCII byte subset, no BOM, semicolon delimiter, CRLF on every record including the final record, no blank/comment lines, no quoted fields, no embedded delimiters/newlines, and no surrounding whitespace. The manifest is independently parsed and validated; it must not be treated as trusted merely because it is syntactically readable.

### 19.2 Record types and exact field layouts

The manifest contains exactly four record types:

| Record | Exact field count | Layout | Purpose |
|---|---:|---|---|
| `V` | 3 | `V;manifest_schema_id;manifest_schema_version` | Identifies the manifest schema |
| `M` | 3 | `M;metadata_key;metadata_value` | One required scalar metadata item |
| `Z` | 3 | `Z;zone_id;transition_count` | One canonical Zone target and its number of `T` records in the data file |
| `L` | 3 | `L;alias_id;target_zone_id` | One Link alias and its terminal canonical Zone target |

Illustrative syntax only; values are examples, not generated release metadata:

```text
V;goldscalper-timezone-manifest;1
M;dataset_version;tzdb-2026f-coverage-1970-2051-v1
M;upstream_tzdb_release;2026f
M;coverage_start_epoch;0
M;coverage_end_epoch;2556144000
Z;Etc/UTC;0
L;UTC;Etc/UTC
```

The illustrative sample is not a complete manifest and must not be used as a fixture or release artifact.

### 19.3 Required metadata keys

Exactly one `M` record MUST exist for each key below. No unknown, missing, or duplicate metadata key is allowed in schema version 1. The order in this list is the canonical order:

1. `dataset_version`
2. `dataset_schema_id`
3. `dataset_schema_version`
4. `upstream_tzdb_release`
5. `source_archive_sha256`
6. `source_archive_bytes`
7. `generator_name`
8. `generator_version`
9. `generator_source_revision`
10. `python_version`
11. `python_build_identity`
12. `build_platform_identity`
13. `generation_config_sha256`
14. `generated_at_utc`
15. `coverage_start_epoch`
16. `coverage_end_epoch`
17. `offset_unit`
18. `timestamp_unit`
19. `data_file_name`
20. `data_file_bytes`
21. `data_file_digest`
22. `zone_count`
23. `alias_count`
24. `transition_count`

Rules:

- `dataset_version` is an immutable, unique identifier for the generated dataset release; its final naming convention remains DG-O08/DG-O09.
- `dataset_schema_id` and `dataset_schema_version` identify the DG-O05 transition-data schema.
- `source_archive_sha256` is the measured SHA-256 of the exact pinned IANA source archive bytes; it is not a substitute for verifying the archive's internal release identity.
- `source_archive_bytes` and `data_file_bytes` are canonical non-negative decimal integers.
- `generator_source_revision` identifies an immutable source/build revision, not a moving branch name.
- `python_version` must match the approved Python 3.14.11 baseline. `python_build_identity` and `build_platform_identity` record the exact interpreter build and platform context required by the build evidence.
- `generation_config_sha256` identifies the exact generation configuration bytes used for the build.
- `generated_at_utc` uses exactly `YYYY-MM-DDTHH:MM:SSZ`. It is provenance metadata; it MUST NOT affect the transition-data bytes.
- `coverage_start_epoch` and `coverage_end_epoch` are signed 64-bit UTC Unix epoch seconds and define the half-open coverage interval. They must match DG-O04's approved interval for this baseline.
- `offset_unit` must be the literal `seconds`; `timestamp_unit` must be the literal `unix-seconds`.
- `data_file_name` is a basename only, with no directory separators, parent traversal, drive prefix, or absolute path. The runtime resolves it only within the designated dataset directory.
- `data_file_digest` carries the algorithm and hexadecimal digest using the grammar `algorithm:hex-digest`. The exact algorithm and signature policy remain DG-O07; this field's grammar does not select an algorithm. The value cannot be accepted as valid until DG-O07 is approved and the algorithm-specific length/character checks are applied.
- Counts must agree with the actual records in the transition-data file and the manifest's `Z`/`L` inventories.

### 19.4 Canonical record order

The complete manifest MUST be emitted and validated in this order:

1. Exactly one `V` record.
2. All 24 required `M` records, in the exact key order in Section 19.3.
3. All `Z` records, sorted by `zone_id` in ascending bytewise ASCII order.
4. All `L` records, sorted by `alias_id` in ascending bytewise ASCII order.

No other record order is valid. A record group cannot reappear after a later group. Duplicate records, duplicate keys, duplicate zone IDs, duplicate alias IDs, unknown record types, unknown metadata keys, and trailing records are rejected.

### 19.5 Lexical and canonical value rules

- All bytes must be ASCII; the file remains valid UTF-8 but uses no non-ASCII code points.
- Semicolon is the only field delimiter. Every record has exactly the specified number of fields.
- Every record ends with CRLF, including the last record. LF-only, CR-only, mixed endings, missing final CRLF, and blank records are invalid.
- No BOM, comments, quoted fields, escaped fields, tabs, spaces, or leading/trailing whitespace are allowed.
- Metadata keys and enumerated values use the exact lowercase spelling specified by the schema. Record discriminators are uppercase single ASCII letters.
- Integer values use canonical base-10 notation: no plus sign, no leading zeroes except `0`, and a minus sign only for negative values. Overflow and partial numeric parses are invalid.
- Digests use lowercase hexadecimal characters. Algorithm-specific digest length validation is deferred to DG-O07.
- Text values must be non-empty and must not contain semicolon, CR, LF, NUL, or control characters.
- Zone and alias identifiers must match the pinned tzdb 2026f inventory and DG-O04 alias policy. The manifest must not introduce a new identifier or silently remap an alias.
- No locale-sensitive formatting, Unicode normalization, automatic newline conversion, or field reordering is permitted.

### 19.6 Cross-artifact consistency and validation

Before a dataset can be considered valid, the generator and runtime validator MUST establish all of the following:

1. The `V` schema identity/version is supported exactly.
2. Every required `M` key appears once, in canonical order, with a valid value.
3. The manifest coverage interval equals the approved generation configuration and the data file's expected coverage.
4. The `Z` inventory exactly matches the canonical Zone targets represented by `Z` records in the DG-O05 data file.
5. Each manifest `Z` transition count equals the number of corresponding `T` records in the data file.
6. The `L` inventory and target mappings exactly match the data file's alias records and resolve to one included canonical Zone target.
7. `zone_count`, `alias_count`, and `transition_count` equal independently counted records.
8. `data_file_name` resolves only to the expected sibling data file; path traversal or an unexpected file is rejected.
9. The data file byte length and digest match the manifest values under the DG-O07-approved digest policy.
10. Both files are fully parsed and validated before any dataset is made available to conversion logic. Partial acceptance is prohibited.

The manifest is metadata, not an authority to override the pinned source, generation configuration, Broker Profile, or Owner-approved coverage. Any conflict is INVALID or CONFLICT and must fail closed.

### 19.7 Determinism and provenance timestamp

Canonicalization fixes record order, field count, value grammar, byte encoding, and line endings. For identical pinned semantic inputs, all deterministic manifest fields and the complete transition-data file MUST be byte-identical.

The `generated_at_utc` field is the sole explicitly time-varying provenance field in this proposal. Reproducibility checks compare the transition-data file byte-for-byte and compare the manifest after excluding only the exact `generated_at_utc` record. No other field may be excluded from the deterministic comparison. A changed timestamp must not change dataset version, data bytes, counts, source/configuration identities, or digest values.

No manifest self-digest is defined here, to avoid recursive serialization. Whether the manifest itself is signed or covered by a release envelope is DG-O07.

### 19.8 MQL5 parsing and path safety

The runtime manifest reader must use strict field-by-field parsing and enforce exact record boundaries, field counts, key order, group order, and lexical rules before converting values. It must not accept permissive numeric parsing, unknown keys, partial files, duplicate metadata, or implicit defaults.

The reader must validate the manifest and data file as a pair. It must not follow paths outside the designated dataset directory or load an arbitrary file name supplied by untrusted metadata. The supported MT5 build must be tested with golden manifest fixtures, including malformed encoding, line endings, missing/duplicate keys, wrong ordering, overflow, mismatched counts, alias mismatch, and data-file digest mismatch.

### 19.9 Acceptance evidence required for DG-O06

Before DG-O06 can be marked accepted:

1. Commit complete golden manifest fixtures with exact expected bytes and record inventories.
2. Test every required metadata key, missing/duplicate/unknown keys, wrong key order, and invalid values.
3. Test canonical integer, timestamp, digest-hex, identifier, and filename/path validation.
4. Test deterministic serialization, including the rule that only `generated_at_utc` is excluded from manifest byte comparison.
5. Test manifest-to-data cross-validation for zone, alias, per-zone transition and total counts.
6. Test mismatched source/configuration identities and unsupported schema versions.
7. Test the MQL5 reader on the supported MT5 build, including CRLF and final-record behavior.
8. Verify that malformed or incomplete manifests cannot activate or partially load a dataset.
9. Keep digest/signature tests aligned with the separately approved DG-O07 policy.

### 19.10 Formal Owner decision record

**Decision date:** 2026-12-26  
**Authority:** Project Owner  
**DG-O06:** **APPROVED** — adopt the complete manifest serialization and canonicalization format in Sections 19.1–19.9: separate manifest file `timezone-manifest-v1.csv`; UTF-8 restricted to the ASCII byte subset with no BOM; semicolon delimiter; CRLF record terminators on every record; exact `V`, `M`, `Z`, and `L` record layouts; the 24 required metadata keys in fixed order; sorted Zone and Link inventories; strict lexical and path rules; cross-artifact consistency validation; reproducibility comparison excluding only the `generated_at_utc` record; and strict MQL5 parsing with fail-closed behavior.  
**Owner note:** Tidak ada.

The Owner approval settles the manifest's proposed physical serialization and canonicalization rules. The approval does not settle the digest algorithm or signature policy, which remain DG-O07. The acceptance evidence in Section 19.9 remains mandatory before implementation/runtime acceptance. This decision does not authorize generator, manifest-writer, or MQL5 runtime implementation and does not approve any broker profile, timezone mapping, symbol mapping, schedule, or runtime integration.


## 20. Owner-approved digest and digital-signature policy — DG-O07

**Status:** OWNER-APPROVED SECURITY POLICY BASELINE  
**Recorded:** 2026-12-26

### 20.1 Approved security model

Adopt the two-layer trust model:

1. **SHA-256 digests** detect accidental corruption and bind exact source/configuration/data bytes to their declared identities.
2. **A detached Ed25519 digital signature** authenticates the canonical manifest and binds the manifest's declared data digest, dataset metadata, coverage, and inventories to a trusted release-signing key.

A digest alone is not proof of authenticity: an actor able to replace both a data file and its manifest can calculate a new digest. Therefore, a manifest must not be trusted for activation solely because its internal SHA-256 fields match.

**Recommendation:** SHA-256 is mandatory for all byte-integrity fields. A valid Ed25519 signature is mandatory before any bundled or synchronized dataset can be accepted for runtime activation. No unsigned fallback is allowed.

### 20.2 SHA-256 digest scope

Use SHA-256 with lowercase hexadecimal output for:

- the exact pinned IANA tzdb source archive bytes;
- the exact generation configuration bytes;
- the exact DG-O05 transition-data file bytes, including every CRLF terminator;
- any separately pinned generator input or release artifact for which the build/release process requires a content identity.

Digest values use the exact form `sha256:<64 lowercase hexadecimal characters>` wherever the manifest schema carries an algorithm-qualified digest. For the source archive field `source_archive_sha256`, use exactly 64 lowercase hexadecimal characters because the field name already fixes the algorithm.

The digest is computed from final on-disk bytes. No newline conversion, text decoding/re-encoding, whitespace normalization, or other transformation may occur before hashing. The measured byte length must be recorded and checked independently.

SHA-256 is used for integrity and content identity, not for authenticity or secrecy. No encryption of timezone data is required by this policy.

### 20.3 Signed release artifact

Use a detached signature sidecar named `timezone-manifest-v1.sig`, separate from the manifest and transition-data files.

The signature sidecar uses the same DG-O05/DG-O06 physical text constraints: UTF-8 ASCII subset, no BOM, semicolon delimiter, CRLF final terminator, no blank lines, no whitespace, and exact field count. It contains exactly one record:

```text
S;ed25519;key_id;signature_hex
```

Where:

- `S` is the signature record discriminator.
- `ed25519` is the exact algorithm identifier.
- `key_id` identifies one trusted public key in the runtime trust registry.
- `signature_hex` is the Ed25519 signature encoded as 128 lowercase hexadecimal characters (64 signature bytes).

The Ed25519 signature input is the **exact complete byte sequence of the canonical manifest file**, including its final CRLF. It does not sign a reserialized object or a normalized text representation. Because the manifest contains the transition-data digest, signature verification authenticates the manifest-to-data binding.

The signature sidecar itself is not included in the signed manifest bytes, avoiding recursive signing. Its record syntax and signature bytes are validated before verification.

### 20.4 Trust anchor and key management

- The runtime must contain or securely receive a pinned trust registry whose integrity is protected by the EA release/configuration governance. A public key supplied only by the candidate dataset or its manifest is not trusted.
- Every trusted key has a stable, unique `key_id`, algorithm identifier, public-key bytes, activation status, and applicable validity/revocation policy.
- The signature's `key_id` must resolve to exactly one active trusted public key. Unknown, duplicated, revoked, not-yet-valid, expired, or algorithm-mismatched keys fail closed.
- Private signing keys must never be embedded in the EA, generator source, repository, test fixtures, manifest, signature sidecar, or runtime logs.
- Private keys must be held by a controlled release-signing environment with restricted access and auditable use. The signing process must not modify the already generated manifest or data file.
- Key rotation requires a separately authorized trust-registry update, overlap/transition policy, test evidence, and immutable release record. A candidate dataset cannot authorize its own signing-key rotation.
- Compromise/revocation handling must reject signatures made by revoked keys according to the protected trust registry. Historical Strategy Tester reproducibility must preserve the trust-policy snapshot needed to explain prior acceptance.

Exact public-key encoding, trust-registry storage location, key custody system, validity interval policy, revocation distribution, and emergency rotation process remain engineering details to be specified before implementation.

### 20.5 Verification and activation sequence

The runtime/release validator MUST perform these checks in order:

1. Read the complete manifest and signature sidecar without accepting partial files.
2. Validate the signature sidecar's encoding, exact field count, algorithm identifier, key ID and signature length.
3. Resolve the key ID against the trusted registry; reject unknown, inactive, revoked or conflicting keys.
4. Verify the Ed25519 signature over the exact manifest bytes.
5. Only after successful signature verification, parse and validate the manifest schema and canonicalization rules.
6. Validate the manifest's source/configuration provenance fields and supported dataset/schema versions.
7. Resolve the data filename within the designated dataset directory; reject path traversal, unexpected paths, symlinks/reparse-point escapes where applicable, or ambiguous files.
8. Verify data-file byte length and SHA-256 against the authenticated manifest.
9. Fully parse DG-O05 records and cross-check Zone, Link, transition and count inventories against DG-O06 manifest records.
10. Make the candidate eligible for atomic activation only after every check succeeds.

Any failure returns an explicit invalid/untrusted status and MUST NOT activate, partially load, silently downgrade, or fall back to an unsigned copy. Existing last-known-good validated data may remain active under the already approved offline-cache policy; it must not be overwritten by a failed candidate.

### 20.6 Python generator and release-signing boundary

The approved Python generator runtime remains Python 3.14.11 with standard-library-only dependencies under DG-O01/DG-O02.

The generator is responsible for deterministic generation and SHA-256 calculation using the standard library. Ed25519 signing is a separate controlled release operation, not a generator runtime dependency. The release-signing implementation/tool and its exact version, dependencies, execution environment, and audit evidence must be separately pinned before signing implementation begins.

The signing operation takes the finalized canonical manifest bytes and produces the detached signature sidecar. It MUST NOT rewrite or normalize the manifest or data file. Reproducibility tests compare unsigned deterministic data/manifest outputs independently from the signature operation; signature bytes may differ only if the signing scheme or release key/input changes, and all such changes must be traceable.

No private key or signing credential may be needed for ordinary generation, validation-only builds, or Strategy Tester runs. Verification requires only the authenticated public trust registry.

### 20.7 Algorithm and compatibility constraints

- SHA-256 and Ed25519 are the only algorithms proposed for DG-O07 v1.
- No automatic algorithm negotiation, downgrade, fallback, or acceptance of unknown algorithm identifiers is allowed.
- Ed25519 verification must be performed by a reviewed implementation with known test vectors and independently verified behavior on the supported runtime platform.
- The MQL5 runtime must not assume that a built-in cryptographic API supports Ed25519 until that exact support is demonstrated on the supported MetaTrader 5 build. If native verification is unavailable, the architecture must explicitly settle a reviewed, supported verification component before runtime implementation; it must not silently omit signature verification.
- A platform-dependent DLL, external executable, or network verification service is not implicitly authorized by this proposal.
- FIPS or jurisdiction-specific cryptographic requirements, if applicable to a deployment, require a separate explicit compatibility decision; no compliance claim is made here.

### 20.8 Required security and acceptance evidence

Before DG-O07 can be marked accepted:

1. Verify SHA-256 against published known-answer test vectors and independent tooling.
2. Verify source archive, configuration and data-file digests from exact bytes, including CRLF behavior.
3. Verify Ed25519 signatures against authoritative positive and negative test vectors.
4. Test modified manifest bytes, modified signature bytes, wrong keys, unknown key IDs, revoked keys, malformed signatures, and algorithm mismatch.
5. Test a validly signed manifest with a modified data file and confirm digest rejection.
6. Test a replaced manifest/data pair with internally consistent digests but no valid trusted signature and confirm rejection.
7. Test partial/truncated signature files, invalid encoding, wrong field counts, and missing final CRLF.
8. Test trust-registry integrity, key rotation, revocation and recovery cases.
9. Demonstrate Ed25519 verification on the exact supported runtime platform/build using the selected reviewed implementation.
10. Demonstrate that failed verification cannot replace or partially load the last-known-good active dataset.
11. Record signer identity/key ID, signing operation provenance, artifact digests, verifier version, trust-registry version, and verification result without exposing private key material.
12. Keep the Python generator dependency set standard-library-only; separately document and pin any signing/verifying component that is not part of the generator.

### 20.9 Formal Owner decision record

**Decision date:** 2026-12-26  
**Authority:** Project Owner  
**DG-O07:** **APPROVED** — adopt the complete digest and digital-signature policy in Sections 20.1–20.8: mandatory SHA-256 for the specified source/configuration/data byte scopes; mandatory detached Ed25519 signatures for bundled and synchronized releases; `timezone-manifest-v1.sig` with the exact `S` record layout; signature over the exact canonical manifest bytes including final CRLF; trusted public-key registry and strict key-ID validation; signing separated from the Python generator; verification before manifest acceptance/data activation; no unsigned fallback; and the specified security acceptance evidence.  
**Owner note:** Tidak ada.

The Owner approval settles the v1 digest and signature policy only. Implementation acceptance still requires all evidence in Section 20.8, including proof that Ed25519 verification works on the exact supported runtime platform/build using a reviewed implementation. Signing/verifying tools, trust-registry deployment, key generation, generator implementation, MQL5 runtime implementation, and broker dataset deployment are not authorized by this decision.


## 21. Owner-approved dataset versioning and artifact naming policy — DG-O08

**Status:** OWNER-APPROVED  
**Recorded:** 2026-12-26

### 21.1 Approved versioning summary

Give every generated timezone dataset an immutable, globally unique `dataset_version`. Store its manifest, transition data and detached signature together in a version-scoped directory. Keep the physical filenames fixed by schema version; the containing dataset directory identifies the immutable release.

This separates four different identities:

- **Dataset version:** identifies one immutable generated dataset release.
- **Dataset schema version:** identifies the physical record and manifest contract (DG-O05/DG-O06).
- **Upstream tzdb release:** identifies the IANA source snapshot (DG-O03).
- **Generator version/source revision:** identifies the tool that produced the artifacts.

These identities MUST NOT be conflated. A generator patch does not silently change a schema version, and a tzdb update does not overwrite an earlier dataset.

### 21.2 Dataset version identifier

Use the following exact ASCII identifier grammar for v1:

`tzds1-<tzdb-release>-<coverage-start>-<coverage-end>-r<revision>`

Where:

- `tzds1` identifies the dataset-version naming family for the v1 dataset contract.
- `<tzdb-release>` is the exact pinned IANA release identifier, for example `2026f`.
- `<coverage-start>` and `<coverage-end>` are UTC calendar dates in `YYYYMMDD` form representing the half-open coverage interval boundaries.
- `<revision>` is a positive, zero-padded, three-digit decimal revision beginning at `001`.

Example for the currently approved DG-O03/DG-O04 baseline:

`tzds1-2026f-19700101-20510101-r001`

The example is a proposed identifier, not an assertion that a dataset has already been generated or accepted.

Validation rules:

- The complete identifier MUST match the exact grammar; no uppercase variation, whitespace, path separators, extra suffixes, or omitted components are accepted.
- The release token MUST match the pinned source archive's internally verified release identity.
- The dates MUST match the manifest coverage interval exactly and MUST represent the approved half-open UTC interval.
- The revision is allocated by the controlled release process, not guessed by the generator from the current directory or wall-clock time.
- A dataset version MUST be unique within the repository/release namespace. Once published, it MUST never be reassigned to different bytes or metadata.
- Any new release candidate that differs in a release-significant field must receive a new revision, even if the tzdb release and coverage dates are unchanged.
- Rebuilding the same pinned inputs with the same generator/build identity and identical deterministic output does not create a new revision; it reproduces the same candidate identity and bytes.

### 21.3 Version-scoped directory and fixed filenames

Use this proposed directory layout:

```text
timezone-datasets/
  tzds1-2026f-19700101-20510101-r001/
    timezone-transitions-v1.csv
    timezone-manifest-v1.csv
    timezone-manifest-v1.sig
```

The directory name MUST equal the manifest's `dataset_version` exactly. The three filenames are fixed for their respective schema/role and MUST match the manifest's `data_file_name`.

Rules:

- A dataset version directory is immutable after publication.
- A directory for an existing dataset version MUST NOT be overwritten, edited in place, or populated with files from a different version.
- A candidate is built in a separate staging directory, fully validated and signed, then published as a new immutable version directory.
- Runtime resolves all three files only within the selected version directory. Manifest-controlled paths remain basename-only as required by DG-O06.
- Relative path traversal, absolute paths, alternate directory roots, unexpected sibling files, and ambiguous duplicate artifacts are rejected.
- No active pointer, current-version alias, or mutable `latest` filename is embedded inside the immutable dataset directory.
- The exact packaging/archive format for distribution is not selected by DG-O08; if a package is used, its contents must preserve the three exact files and byte identities.

### 21.4 Version allocation and release-significant changes

A new dataset revision is required when any release-significant input or output changes, including:

- upstream tzdb release or exact source archive identity;
- included Zone/Link inventory or alias-to-target mapping;
- coverage start/end;
- transition data bytes, baseline offsets, transition count or semantics;
- manifest schema or manifest metadata contract;
- generation configuration or a semantic configuration value;
- generator implementation/version where the resulting release metadata or accepted generation process changes;
- digest/signature policy or signing identity when the published trust artifact is being reissued under a changed policy;
- any correction to an already published artifact or its provenance.

Revision allocation MUST be explicit and monotonic within a given `tzdb-release + coverage-start + coverage-end` family. A later revision does not replace the earlier one; it creates a new immutable dataset release.

The release process MUST compare the candidate against the existing version inventory before publication. A collision with different bytes or metadata is a release error, not permission to overwrite.

### 21.5 Schema and compatibility policy

- The `v1` suffix in the transition-data and manifest filenames identifies their respective schema major version, not the dataset revision.
- A v1 runtime loader may accept only the exact supported v1 manifest and data schema identifiers/versions.
- Unknown major schema versions, unsupported minor/feature versions, unknown mandatory fields/record types, or incompatible semantics MUST be rejected. No best-effort parsing or silent downgrade is allowed.
- A backward-compatible schema evolution still requires an explicit schema versioning rule and new acceptance fixtures before a loader may accept it. DG-O08 does not invent an unapproved minor-version policy.
- A breaking record layout, encoding, canonicalization, signature-input, or interpretation change requires a new schema major version and a separately reviewed loader contract.
- Dataset version changes do not automatically imply a schema change. Multiple immutable dataset versions may share the same v1 schema.
- The manifest schema version and transition-data schema version must be validated independently; their supported pairing must be explicit in the runtime.

### 21.6 Broker Profile and dataset binding

Broker Profile versioning is a separate governance concern. A broker profile that selects an IANA timezone dataset MUST explicitly bind to a concrete immutable `dataset_version`, not to a mutable `latest` alias or an unqualified tzdb label.

The profile must also identify its timezone/alias mapping and provenance. A dataset version alone does not prove that a broker uses that timezone or that its server timestamp has been correctly converted to UTC.

A fixed-offset broker profile remains separately validated and must not be represented as an inferred IANA mapping. If a profile's referenced dataset version is unavailable, unsupported, invalid, or outside coverage, dependent time conversion remains UNKNOWN and dependent new exposure/pending fills remain fail-closed.

A later dataset update does not silently rewrite a broker profile's dataset binding. Any binding change requires an explicit profile revision and its own validation.

### 21.7 Strategy Tester and reproducibility pinning

Every deterministic Strategy Tester fixture, optimization/replay dataset, or historical validation record that depends on timezone conversion MUST pin:

- exact `dataset_version`;
- manifest SHA-256 or another immutable manifest byte identity recorded in the test metadata;
- transition-data SHA-256 and byte length;
- signature key ID and signature-verification result;
- supported manifest/data schema versions;
- trust-registry version/snapshot used for verification;
- relevant Broker Profile version and timezone mapping identity.

A test MUST NOT resolve `latest`, a floating branch, or a mutable alias at runtime. If the pinned dataset is missing or fails verification, the test must fail with an explicit unavailable/invalid result rather than silently substituting a newer version.

Old pinned datasets and their fixtures must remain available for reproducibility under the project's retention policy. A newer tzdb release creates a new dataset version and must not alter the bytes or results of an earlier pinned test baseline.

### 21.8 Active-version selection and rollback boundary

Dataset version directories remain immutable. Selection of which validated version is active is a separate mutable runtime/cache control record governed by the previously approved controlled synchronization and offline-cache architecture.

Activation MUST be atomic: the runtime must finish signature, digest, schema, semantic, coverage and cross-artifact validation before changing the active-version reference. A failed candidate leaves the previous last-known-good version active and untouched.

Rollback changes the active reference to a previously validated immutable version; it does not edit, rename, or rebuild either version directory. A rollback target must still satisfy current trust/revocation and compatibility policy. If the signing key has been revoked or the version is otherwise no longer trusted, rollback must not bypass that policy.

The storage path, active-pointer representation, locking/concurrency mechanism, retention duration, garbage-collection policy and operator recovery procedure remain separate implementation decisions and are not selected here.

### 21.9 Acceptance evidence required for DG-O08

Before DG-O08 can be marked accepted:

1. Validate positive and negative dataset-version identifier fixtures, including invalid release tokens, dates, revisions, case and path characters.
2. Prove the identifier dates exactly match the manifest's half-open UTC coverage interval.
3. Test directory-name/manifest-version mismatch rejection.
4. Test collision handling and prove an existing immutable version cannot be overwritten or mixed with another release.
5. Test a new revision for each release-significant change category.
6. Verify fixed filenames and exact three-file membership for a published dataset directory.
7. Test rejection of unknown schema versions and unsupported schema pairings.
8. Test Broker Profile binding to an exact dataset version and rejection of missing/invalid versions.
9. Demonstrate Strategy Tester fixtures pin exact dataset, schema, trust-registry and Broker Profile identities without floating aliases.
10. Demonstrate that a newer dataset does not alter prior pinned test inputs or results.
11. Test atomic activation and rollback to an eligible last-known-good immutable version.
12. Verify all version, manifest, data, signature and trust identities are recorded without private-key material.

### 21.10 Formal Owner decision record

**Decision date:** 2026-12-26  
**Authority:** Project Owner  
**DG-O08:** **APPROVED** — adopt the complete dataset versioning and artifact naming policy in Sections 21.1–21.9, including the exact dataset-version grammar and example; explicit monotonic revision allocation; immutable version-scoped directories and fixed artifact filenames; release-significant change rules; strict schema compatibility and fail-closed behavior; concrete immutable dataset-version binding in Broker Profiles; exact dataset/schema/trust/Broker Profile pinning in Strategy Tester records; and the separate atomic active-version selection and eligible rollback boundary.  
**Owner note:** Tidak ada.

The Owner approval settles the DG-O08 versioning and artifact-governance policy only. All acceptance evidence in Section 21.9 remains mandatory before implementation acceptance. This decision does not authorize dataset generation, release packaging, signing/verifying implementation, active-pointer implementation, Broker Profile implementation, MQL5 runtime implementation, or broker dataset deployment.


## 22. Owner-approved build integration and artifact-retention policy — DG-O09

**Status:** OWNER-APPROVED  
**Recorded:** 2026-12-26

### 22.1 Approved build-integration summary

Adopt a repository-local generator layout with one stable command-line entry point, a dedicated timezone-dataset CI job using the exact Owner-approved Python 3.14.11 toolchain, and a separate manually authorized release-validation path. Keep generation and verification reproducible and offline after the pinned source archive is provisioned.

CI MUST validate candidate generation but MUST NOT sign, activate, deploy, or publish a production dataset. Release signing remains a separate controlled operation under DG-O07. A signed dataset becomes a canonical immutable repository artifact only through a reviewed change that adds a new version directory; no workflow may overwrite an existing dataset version.

This policy is limited to build/release integration. It does not authorize generator, signer, verifier, Broker Profile, runtime loader, or activation implementation.

### 22.2 Repository paths

Use the following proposed repository layout:

~~~text
goldscalper-ea/
  config/
    timezone-dataset-v1.json
    timezone-source-lock-v1.json
  data/
    timezone-source/
      tzdb-2026f.tar.lz
  tools/
    timezone_dataset/
      ... generator modules ...
  scripts/
    generate_timezone_dataset.py
  tests/
    timezone_dataset/
      ... generator and validation tests ...
    fixtures/
      timezone_dataset/
        2026f/
          ... immutable golden fixtures ...
timezone-datasets/
  tzds1-2026f-19700101-20510101-r001/
    timezone-transitions-v1.csv
    timezone-manifest-v1.csv
    timezone-manifest-v1.sig
~~~

Path responsibilities:

- **config/timezone-source-lock-v1.json** records the exact upstream release, archive filename, measured byte length, SHA-256, and source identity. The digest and byte length MUST be measured from the acquired official archive; they MUST NOT be guessed or copied from an unverified source.
- **data/timezone-source/tzdb-2026f.tar.lz** is the proposed immutable, version-controlled source input for the approved baseline. CI consumes these exact repository bytes and MUST NOT download a moving or replacement archive.
- **config/timezone-dataset-v1.json** contains the explicit generation configuration and approved coverage/identifier policy. Semantic changes require review and a new dataset revision under DG-O08.
- **tools/timezone_dataset/** contains the standard-library-only generator implementation. It MUST NOT contain signing private keys or signing credentials.
- **scripts/generate_timezone_dataset.py** is the single stable CLI entry point. It delegates to the implementation under tools/timezone_dataset/; callers and CI MUST NOT invoke internal modules directly.
- **tests/timezone_dataset/** contains generator tests. **tests/fixtures/timezone_dataset/<tzdb-release>/** contains immutable golden and negative fixtures tied to their source, configuration, generator and schema identities.
- **timezone-datasets/<dataset_version>/** is the canonical repository location for a fully accepted, signed, immutable dataset release and MUST contain exactly the three DG-O08 files.

Temporary build and candidate output MUST be written to an explicitly supplied external staging directory (for example, the operating system temporary directory or CI runner temporary directory), not into a published version directory. The generator MUST refuse to write to an existing published dataset-version directory.

### 22.3 Stable command-line entry point

Use this command shape for a normal candidate build:

~~~powershell
python scripts/generate_timezone_dataset.py --source data/timezone-source/tzdb-2026f.tar.lz --source-lock config/timezone-source-lock-v1.json --config config/timezone-dataset-v1.json --output-dir <candidate-staging-directory> --check-reproducibility
~~~

The exact CLI contract MUST support the explicit arguments required by Section 10 and MUST expose:

- **--source:** exact pinned source archive path;
- **--source-lock:** source identity/digest lock file;
- **--config:** generation configuration path;
- **--output-dir:** new candidate staging directory;
- **--validate-only:** validate an existing unsigned generator candidate without regenerating it;
- **--check-reproducibility:** run two clean generations from identical pinned inputs and compare deterministic data/manifest bytes and digests.

The entry point MUST reject missing arguments, unknown options, conflicting modes, an existing non-empty output directory, and paths escaping the designated staging/output boundary. It MUST return non-zero on any failure. The reproducibility mode MUST use clean isolated output directories and MUST NOT use or mutate the published dataset directory.

Generator --validate-only is limited to the generator's data/manifest structural, semantic and digest checks. It is NOT proof of Ed25519 signature validity, trusted-key status, runtime compatibility, or activation eligibility. Signature verification remains a separate DG-O07 release/runtime gate.

The command MUST work without network access once the pinned archive and configuration are provisioned. It MUST NOT invoke an implicit package installation, fetch an alternate archive, or infer a source version from a URL.

### 22.4 Continuous-integration stages

Add a dedicated timezone-dataset validation job to the existing .github/workflows/ci.yml; do not change the existing general EA CI Python baseline solely to accommodate this tool.

The dedicated job MUST:

1. Check out the exact PR head or pushed commit being validated.
2. Provision Python **3.14.11** exactly, recording interpreter build and platform identity.
3. Install no third-party generator runtime dependencies and perform no network source acquisition.
4. Verify the source archive against the source-lock's release identity, byte length and SHA-256.
5. Validate the explicit generation configuration and source-lock.
6. Run timezone generator unit, negative, golden, boundary and property tests.
7. Generate twice into separate clean staging directories and compare deterministic data/manifest bytes and digests.
8. Run the generator's independent output validation.
9. Confirm that no published dataset directory, existing fixture, EA source, strategy, parameter, ADR, or CSV schema was modified by the job.
10. Emit a concise machine-readable CI evidence summary containing commit SHA, Python/platform identity, source/config digests, generator identity, schema versions, candidate dataset identity, output digests, test result and reproducibility result.

The existing general CI workflow currently provisions Python 3.13 for its existing Python/source-lint job. DG-O09 proposes a separate exact-version job for timezone-dataset generation; it does not silently change that existing job or the broader EA toolchain baseline.

The timezone CI job MUST run for pull requests and relevant pushes, with a manual workflow_dispatch path for repeat validation. It MUST use read-only repository permissions. Pull-request CI MUST NOT access signing credentials, mutate repository contents, publish a dataset, or activate a runtime version.

### 22.5 Release-validation and publication boundary

Use a separate workflow, proposed at .github/workflows/timezone-dataset-release.yml, with manual workflow_dispatch only. It MUST accept an explicit immutable source commit and exact dataset_version; it MUST NOT resolve a floating branch, latest, or an implicit current version.

The release workflow is a validation/publication gate, not the signing service:

1. It may run only against a reviewed commit on the protected release base after the required Owner authorization to prepare that dataset release.
2. It verifies the exact source/configuration/toolchain identities and regenerates the candidate in clean staging.
3. It verifies the signed manifest, trusted key ID, exact manifest signature input, data digest/byte length, DG-O05/DG-O06 cross-artifact consistency, and DG-O08 version/directory rules using a separately selected and reviewed verifier.
4. It checks that the target version directory does not already exist and rejects any collision or attempted overwrite.
5. It checks the full DG-O08 and DG-O09 acceptance evidence before the dataset can be considered release-eligible.
6. The canonical dataset is added through a reviewed repository change containing a new immutable timezone-datasets/<dataset_version>/ directory. The workflow MUST NOT force-push, bypass branch protections, replace an existing version, or mutate an older dataset.

No release workflow may sign artifacts or hold signing private keys. The DG-O07 signing operation remains outside ordinary CI in a controlled signing environment. Until the signing/verifying components, trusted-key registry handling, and exact runtime verification evidence are separately selected and accepted, the signed-release workflow MUST remain disabled or non-publishing. A CI-generated unsigned candidate is never a production release and MUST NOT be represented as one.

### 22.6 Artifact and evidence retention

Adopt the following retention distinction:

- **Canonical source input:** retain the exact pinned tzdb archive and source-lock in version control for as long as any dataset or test baseline depends on them. Do not replace the archive in place.
- **Published dataset releases:** retain every accepted timezone-datasets/<dataset_version>/ directory indefinitely in repository history. No automatic garbage collection, pruning, rewrite, or overwrite is permitted under this policy.
- **Golden fixtures and Strategy Tester references:** retain old fixture bytes and exact dataset references for reproducibility. A new tzdb release or dataset revision MUST NOT rewrite a prior baseline.
- **CI candidate outputs and diagnostic evidence:** these are non-canonical, temporary evidence only. If uploaded as GitHub Actions artifacts, propose a 30-day retention period. Their expiration MUST NOT affect canonical dataset or fixture retention.
- **Logs:** record enough non-secret information to reproduce and audit a build. Never record private signing keys, credentials, or unrelated account information.

GitHub Actions artifacts MUST NOT be the only retained copy of a published dataset, source archive, golden fixture, or Strategy Tester dependency. No retention policy may delete a dataset still referenced by a retained test, Broker Profile, release record, or runtime package.

### 22.7 Failure, permissions and immutability controls

- PR and ordinary CI jobs use read-only repository permissions and have no signing secrets.
- A failed generation, validation, reproducibility comparison, signature check, or version collision MUST fail the job and MUST NOT create or replace a published dataset directory.
- Candidate staging directories are isolated from canonical dataset directories.
- A release workflow MUST reject an existing dataset-version path even when the candidate bytes appear identical; an existing release is immutable and must be referenced, not rewritten.
- A correction to a published dataset requires a new DG-O08 revision and a reviewed release record.
- No workflow may activate a dataset in MetaTrader, alter a Broker Profile, deploy to a broker, or change a Strategy Tester baseline automatically.
- Logs and CI evidence MUST preserve exact commit, toolchain, source, config, generator, schema, dataset, digest, signature key ID and verification-result identities without exposing secret material.

### 22.8 Proposed build/release sequence

The intended sequence is:

1. Owner-approved source lock and configuration are committed.
2. Dedicated CI verifies source identity and runs deterministic generator/test gates under Python 3.14.11.
3. A candidate is generated only in isolated staging.
4. The candidate's canonical manifest is signed separately in the controlled DG-O07 signing environment.
5. A release-validation process verifies the signature, trust registry, digests, schema, semantic coverage, version identity and cross-artifact consistency.
6. The exact three-file immutable version directory is submitted through a reviewed repository change.
7. After acceptance, Strategy Tester fixtures and Broker Profiles may reference the exact immutable dataset version only through their own approved changes and validation gates.

This sequence does not authorize any runtime activation or broker deployment. It also does not select an archive packaging format or runtime handoff mechanism; those remain under DG-O12.

### 22.9 Acceptance evidence required for DG-O09

Before DG-O09 can be marked accepted:

1. Verify every proposed repository path exists in the implementation and has one unambiguous responsibility.
2. Demonstrate that the stable CLI entry point accepts the explicit source, lock, config, output and validation/reproducibility arguments.
3. Demonstrate that the CLI rejects malformed arguments, path escapes, non-empty output directories and writes targeting published versions.
4. Verify Python 3.14.11 exact interpreter/build/platform identity in local and CI evidence.
5. Verify generator runtime uses only the Python standard library and generation runs without network access after source provisioning.
6. Verify the dedicated CI job runs on pull requests, relevant pushes and manual dispatch, and does not change the existing general EA CI Python baseline.
7. Demonstrate two-clean-build byte identity for deterministic transition and manifest artifacts.
8. Demonstrate PR CI has no signing credentials, no write permission and no dataset publication/activation capability.
9. Verify the release workflow requires an explicit immutable commit and dataset version and rejects floating references.
10. Demonstrate release validation checks DG-O07 signature/trust evidence and DG-O05/DG-O06/DG-O08 cross-artifact rules before release eligibility.
11. Demonstrate existing dataset-version directories cannot be overwritten and failed candidates cannot change canonical artifacts.
12. Verify canonical source, dataset and golden fixture retention is independent of expiring CI artifacts.
13. Verify CI diagnostic artifacts, if enabled, use the approved retention period and contain no secret material.
14. Verify the workflow cannot deploy, activate, or alter Broker Profiles/Strategy Tester baselines.
15. Produce a scope/diff audit proving no strategy, parameter, EA runtime, CSV schema, prior fixture, or previously published dataset was changed by the build-integration work.

### 22.10 Owner decision record

- **Decision ID:** DG-O09
- **Decision date:** 2026-12-26
- **Authority:** Project Owner
- **Decision:** **APPROVED — entire recommendation**
- **Owner note:** Tidak ada.

The Project Owner approves the complete build-integration and artifact-retention policy in Sections 22.1–22.8 without modification. This approval includes the repository layout, stable CLI contract, dedicated Python 3.14.11 CI job alongside the existing Python 3.13 general CI job, manual release-validation boundary, separate DG-O07 signing process, immutable canonical dataset retention, proposed 30-day retention for non-canonical CI artifacts, and the stated permission/failure controls.

The acceptance evidence in Section 22.9 remains mandatory. This policy approval does not itself establish implementation acceptance, generator acceptance, release eligibility, runtime compatibility, or B1 acceptance. Each required evidence item must be produced and reviewed at its applicable implementation gate.

**Implementation boundary:** DG-O09 approval establishes the policy baseline but does not, by itself, authorize implementation or publication. Generator code, source archive acquisition/commit, configuration, fixtures, CI/release workflow changes, signing/verifying components, release artifacts, runtime integration, dataset activation, Broker Profile changes, Strategy Tester baseline changes, and broker deployment remain subject to their applicable implementation authorization and acceptance gates.

## 23. Owner-approved golden corpus governance — DG-O10

**Status:** OWNER-APPROVED  
**Recorded:** 2026-12-26  
**Decision authority:** Project Owner

### 23.1 Purpose and governance boundary

Establish a controlled, reviewable golden corpus for the timezone dataset generator. The corpus is the fixed expected-result baseline used to detect semantic, serialization, boundary, provenance, and regression defects across generator revisions and tzdb dataset releases.

The golden corpus is test evidence, not a production timezone dataset and not a substitute for the pinned IANA source archive, the generator's independent validation path, or later MQL5/runtime cross-implementation tests.

This proposal MUST NOT change:
- the DG-O03 pinned tzdb release or source identity;
- the DG-O04 timezone inventory or UTC coverage;
- the DG-O05 transition-data serialization;
- the DG-O06 manifest serialization;
- the DG-O07 digest/signature policy;
- the DG-O08 dataset-versioning policy;
- the DG-O09 build/CI/release boundaries;
- any Broker Profile, Strategy Tester baseline, EA runtime, strategy, parameter, or CSV schema.

### 23.2 Corpus classes and repository location

Adopt two distinct fixture classes under the DG-O09 repository layout:

1. **Golden semantic fixtures** under `tests/fixtures/timezone_dataset/<tzdb-release>/golden/`. These contain compact, deterministic test inputs and independently established expected semantic results for selected zones and UTC/local-time boundary cases.
2. **Negative and robustness fixtures** under `tests/fixtures/timezone_dataset/<tzdb-release>/negative/`. These contain deliberately malformed, incomplete, contradictory, unsupported, truncated, digest-mismatched, or otherwise invalid test inputs and the exact expected rejection classification.

The test suite and fixture index remain under `tests/timezone_dataset/`. Fixtures MUST NOT be stored inside `timezone-datasets/<dataset_version>/`, because production dataset directories are reserved for the exact three DG-O08 release artifacts.

Use a version-controlled corpus index at:

`tests/fixtures/timezone_dataset/<tzdb-release>/corpus-index-v1.csv`

The index MUST identify each case by a stable, unique ASCII case ID and record at least:
- fixture class and relative fixture path;
- source tzdb release and source archive SHA-256 identity;
- relevant generation configuration identity;
- applicable data/manifest schema versions;
- expected outcome (VALID, INVALID, CONFLICT, or UNKNOWN, as applicable);
- semantic category and boundary classification;
- expected-result provenance/reference;
- corpus baseline identifier and case revision.

The index is a test-governance artifact, not a replacement for DG-O06 production manifest and MUST NOT be consumed as a runtime dataset manifest.

### 23.3 Required golden semantic coverage

The v1 corpus MUST contain explicit cases for, at minimum:

1. A zone with no transition in the tested interval.
2. A forward offset transition and the exact skipped local-time interval.
3. A backward offset transition and the exact repeated local-time interval, with both UTC candidates.
4. A non-one-hour offset change.
5. A historical second-level offset where present in the pinned tzdb source.
6. Multiple transitions in one zone and correct chaining of before/after offsets.
7. A transition exactly at coverage start and the initial baseline-offset rule.
8. A transition exactly at coverage end and the half-open interval exclusion rule.
9. UTC instants immediately before, exactly at, and immediately after selected transition boundaries, at the dataset's one-second precision.
10. Alias/Link resolution preserving the requested alias identity and resolving only through the approved DG-O04 mapping.
11. At least one zone with a negative UTC offset and one with a positive UTC offset.
12. A no-DST/fixed-offset-like IANA zone, without treating it as authorization for a broker fixed-offset profile.
13. Local-time conversion classification for unique, skipped, and repeated wall-clock values.
14. Exact baseline and transition continuity across adjacent periods.

Every boundary case MUST state its exact UTC epoch and expected offset/result. Broad descriptions such as “around DST change” are not sufficient expected results.

### 23.4 Required negative and robustness coverage

The negative corpus MUST include cases for:
- unknown or unsupported zone IDs and unknown aliases;
- invalid alias targets, alias cycles, duplicate aliases, and alias/Zone identity conflicts where representable;
- missing baseline records and incomplete coverage;
- out-of-range transitions and invalid coverage boundaries;
- duplicate identical transition records and conflicting records at the same zone/instant;
- non-monotonic transitions and offset-before chaining mismatch;
- integer overflow, malformed integer syntax, invalid signs, and unsupported precision;
- malformed encoding, BOM, LF-only or mixed line endings, missing final CRLF, blank records, extra fields, whitespace, invalid ordering, and unknown record types;
- incorrect record counts, data byte length, SHA-256, manifest cross-reference, dataset-version/directory mismatch, and schema mismatch;
- malformed/truncated signature sidecars, invalid signature encoding, unknown key IDs, and invalid signatures, using public test keys/vectors only;
- output-directory collision, path escape, pre-existing published-version target, and failure-path isolation;
- source archive release mismatch, source digest mismatch, malformed archive, and unavailable required source data.

Each negative case MUST assert the precise expected failure class and, where stable and useful, the validation rule/error code. Tests MUST NOT depend on brittle full diagnostic prose when a stable machine-readable classification is available.

### 23.5 Independent expected-result provenance

Golden expected results MUST NOT be generated solely by the production generator under test and then accepted as their own oracle.

For every golden semantic case, record the provenance method and reference evidence. The preferred process is:
1. derive the case's source facts from the exact pinned IANA tzdb 2026f source bytes;
2. establish expected transition instants and offsets using an independently reviewed extraction/reference path that is not the production generator implementation;
3. independently calculate UTC/local-time candidate expectations from those offsets;
4. cross-check representative cases against a second independent reference or published authoritative source where feasible; and
5. record the exact source revision, tool/version, commands or procedure, and resulting evidence in the fixture provenance record.

Any external compiler, parser, library, or reference utility used to establish expected results MUST be separately identified and version-pinned in the provenance evidence. It MUST NOT become an unrecorded runtime dependency of the Python generator, whose standard-library-only constraint remains unchanged.

Where an independent tool is not available or cannot be pinned, the fixture MUST be marked as lacking independent corroboration and MUST NOT be the sole evidence for a critical transition/boundary rule. The limitation must be explicit; do not imply independence that has not been demonstrated.

Synthetic fixtures MAY be used to test parser and semantic edge cases that are difficult to obtain from the pinned real-world source. They MUST be labelled synthetic and MUST NOT be presented as historical IANA facts.

### 23.6 Immutability, baseline identity, and update policy

Adopt an explicit corpus baseline identity, proposed as `tzgc1-<tzdb-release>-r<revision>`, with a positive zero-padded three-digit revision. This identifier is separate from DG-O08 `dataset_version`; a corpus revision MUST NOT be treated as a dataset release revision.

Once a corpus baseline is accepted:
- existing fixture bytes, case IDs, expected results, provenance records, and index entries MUST NOT be silently rewritten or deleted;
- a correction or changed expected result MUST be proposed as a new corpus revision with a documented reason, old/new digest comparison, and impact analysis;
- new cases SHOULD be additive and retain stable case IDs;
- an invalidated case MUST be marked superseded in a new index/baseline record rather than erased from history;
- any change to a golden expected result MUST have independent evidence and explicit Owner approval;
- routine generator refactoring MUST NOT automatically refresh golden outputs.

A new tzdb release requires a new release-scoped fixture set and corpus baseline. It MUST NOT overwrite or silently reinterpret the prior tzdb release's fixtures. The previous corpus remains available for historical reproducibility under DG-O09 retention rules.

The proposed initial baseline identifier is `tzgc1-2026f-r001`. This is a naming proposal only; it does not claim that the corpus exists or has passed validation.

### 23.7 Test execution and CI controls

The dedicated DG-O09 timezone CI job MUST:
- discover and execute every case listed in the applicable corpus index;
- fail if an indexed fixture is missing, unindexed fixture files are present where prohibited, a case ID is duplicated, or a fixture digest differs from its recorded identity;
- report pass/fail by stable case ID and corpus baseline;
- run deterministic property tests with recorded seeds in addition to fixed golden cases;
- keep golden expected-result comparisons separate from generator self-validation;
- prohibit CI from rewriting, regenerating, auto-accepting, or committing fixture baselines;
- emit a machine-readable summary with corpus baseline ID, index digest, fixture count by class, passed/failed case IDs, source/config/schema identities, and test commit SHA.

CI may upload diagnostic test outputs under the DG-O09 non-canonical 30-day artifact retention proposal. Canonical fixture bytes, index, provenance and accepted baseline history MUST remain in repository history and MUST NOT depend on CI artifact retention.

The later MQL5/runtime cross-implementation gate in Section 9.3 MUST consume the same pinned golden semantic vectors or an explicitly versioned compatible export. It MUST NOT regenerate expected values from the MQL5 implementation being tested.

### 23.8 Change control and Owner authority

The Project Owner is the authority for:
- accepting the initial golden corpus baseline;
- accepting any change to a previously accepted expected result;
- accepting a new corpus baseline revision that changes semantic expectations or the scope of required coverage;
- approving any exception to the required golden coverage or independent-provenance standard.

Ordinary additive negative cases or additional non-conflicting diagnostic cases may be proposed through a reviewed change, but they MUST preserve prior accepted fixtures and MUST pass the existing CI gates. A change that alters expected semantics, weakens a required test, removes a case, or changes the provenance basis requires explicit Owner approval.

No generator, CI workflow, or release workflow may auto-approve a corpus update. No fixture update may be bundled as an incidental side effect of a generator code change.

### 23.9 Acceptance evidence required for DG-O10

Before DG-O10 can be marked accepted, provide:

1. A complete corpus index with unique stable case IDs and exact fixture paths.
2. A fixture inventory proving all Section 23.3 semantic categories are covered.
3. A negative-fixture inventory proving all applicable Section 23.4 rejection categories are covered.
4. Provenance records tying each real-world golden case to exact tzdb source identity and independent expected-result evidence.
5. Evidence that production-generator output was not used as the sole oracle for any golden expected result.
6. Pinned identities for any external independent reference tools and documented procedures/commands.
7. Exact UTC epochs, offsets, and expected candidate classifications for all transition-boundary fixtures.
8. A test proving every indexed fixture is discovered and missing, duplicate, altered, or prohibited unindexed fixtures fail CI.
9. A test proving fixture baselines cannot be silently rewritten or deleted by generation or CI.
10. A reproducible corpus digest/index-digest report and deterministic property-test seed record.
11. Evidence that the same pinned golden vectors are available for the later independent MQL5/runtime comparison gate.
12. An immutable-history and update-procedure demonstration, including a proposed corpus revision and explicit Owner approval path.
13. A scope/diff audit confirming DG-O10 changes do not alter production dataset artifacts, source archive, generator behavior, Broker Profiles, Strategy Tester baselines, EA runtime, strategy, parameters, or CSV schema.

### 23.10 Formal Owner decision record

- **Decision ID:** DG-O10
- **Decision date:** 2026-12-26
- **Authority:** Project Owner
- **Decision:** **APPROVED — entire recommendation**
- **Owner note:** Tidak ada.

The Project Owner approves the complete golden corpus governance policy in Sections 23.1–23.9 without modification. This approval includes the fixture taxonomy and repository locations; corpus index and proposed baseline identity; mandatory semantic and negative coverage; independent expected-result provenance; immutable fixture and expected-result history; controlled baseline revision/update procedure; CI discovery, integrity and no-auto-regeneration controls; later MQL5/runtime reuse of pinned golden vectors; and explicit Owner authority over semantic baseline changes and exceptions.

The acceptance evidence in Section 23.9 remains mandatory. This policy approval does not itself establish corpus implementation acceptance, generator acceptance, release eligibility, runtime compatibility, or B1 acceptance. Each required evidence item must be produced and reviewed at its applicable implementation gate.

**Implementation boundary:** DG-O10 approval establishes the golden corpus governance policy only. It does not, by itself, authorize fixture generation, initial corpus publication, golden expected-result approval beyond this policy decision, generator implementation, CI workflow changes, production dataset release, signing/verifying implementation, runtime integration, dataset activation, Broker Profile changes, Strategy Tester baseline changes, or broker deployment. Those activities remain subject to their applicable implementation authorization and acceptance gates.


## 24. Owner-approved validity and expiry policy — DG-O11

**Status:** OWNER-APPROVED  
**Recorded:** 2026-12-26  
**Decision authority:** Project Owner

### 24.1 Purpose and separation of validity dimensions

Define when a timezone dataset and its associated Broker Profile may be relied upon by the EA, including when the EA is operating offline and has only a previously synchronized local dataset.

DG-O11 MUST keep the following validity dimensions separate. A positive result in one dimension MUST NOT override a failure or UNKNOWN result in another:

1. **Artifact integrity and authenticity:** whether the exact dataset release is structurally valid, digest-consistent, correctly signed, and trusted under DG-O07.
2. **Dataset identity and compatibility:** whether the immutable dataset version, schema, source identity, manifest, signature, and runtime-supported schema are mutually consistent under DG-O03 through DG-O08.
3. **UTC coverage validity:** whether the UTC instant required for conversion is inside the dataset's declared half-open coverage interval.
4. **Broker Profile validity:** whether the profile binding the broker/server timestamp convention to a timezone or explicit fixed-offset policy is approved, internally consistent, and within its own declared validity interval.
5. **Time-source validity:** whether the UTC reference used to evaluate validity and coverage is sufficiently trustworthy and has sufficiently bounded uncertainty.
6. **Operational/revocation status:** whether the dataset, signing key, or Broker Profile has been explicitly revoked or superseded under an approved control.

No single generic `valid` flag may conceal which dimension failed. Diagnostics and test evidence MUST identify the failed dimension and its result classification.

### 24.2 Dataset validity and expiry semantics

**Proposed recommendation: an immutable dataset release has no automatic wall-clock expiry solely because time has passed or a newer tzdb release exists.**

A dataset release remains eligible for use only while all of the following are true:
- exact dataset identity and schema are supported by the consuming runtime;
- the canonical manifest and all referenced artifacts pass DG-O05/DG-O06 structural and cross-artifact validation;
- SHA-256 digests match the exact bytes;
- the DG-O07 detached Ed25519 signature verifies against a currently trusted, non-revoked key;
- the dataset has not been explicitly revoked;
- the requested UTC instant is inside its declared coverage interval; and
- the associated Broker Profile is independently valid under Section 24.3.

A newer tzdb release MUST NOT, by its existence alone, invalidate an older immutable dataset. Updating to a newer dataset requires a separately validated release and an explicit controlled profile/activation change. The EA MUST NOT silently substitute a newer dataset for the version pinned by a Broker Profile or Strategy Tester baseline.

Dataset coverage end is not to be treated as an invented expiry timestamp. It is a hard data-availability boundary: conversions requiring an instant at or beyond `coverage_end_utc` return UNKNOWN and MUST NOT extrapolate or reuse the final known offset.

If a future policy requires a dataset-level `not_after` or scheduled expiry independent of coverage, that field, its UTC semantics, renewal process, offline behavior, and Owner authority MUST be explicitly versioned and approved. No such timestamp or default duration is introduced by this proposal.

### 24.3 Broker Profile validity and dataset binding

Each Broker Profile that uses an IANA timezone dataset SHOULD carry an explicit validity envelope and exact dataset binding. The proposed minimum fields are:
- immutable Profile ID and Profile revision;
- broker/server identity scope to which the profile applies;
- exact `dataset_version` and expected dataset/manifest digest identity;
- exact IANA zone or explicit fixed-offset policy identity;
- server timestamp convention and the approved UTC interpretation;
- `valid_from_utc` inclusive;
- `valid_until_utc` exclusive, or an explicit Owner-approved non-expiring profile policy;
- profile approval/provenance identity and status.

The profile validity interval MUST be evaluated against a trusted UTC reference, not local machine timezone or an assumed broker server clock. A profile MUST NOT be extended merely because a cached dataset remains available.

A profile that is outside its validity interval, revoked, unrecognized, inconsistent with the selected dataset, or missing required identity evidence returns UNKNOWN/INVALID as appropriate. The runtime MUST NOT infer a replacement zone from broker name, geographic location, another broker's profile, current server offset, or host operating-system settings.

Fixed-offset broker profiles remain a separate explicit policy and MUST NOT be synthesized from a nearby IANA zone. A profile's fixed offset and validity conditions must be independently validated.

### 24.4 Trusted UTC reference and clock uncertainty

Validity and coverage checks require a UTC reference with a known source and bounded uncertainty. The runtime MUST NOT assume that the workstation clock, VPS clock, terminal local time, or broker server timestamp is accurate merely because it is available.

The implementation MUST expose:
- UTC reference source and its trust/health classification;
- last successful synchronization or calibration evidence, where applicable;
- estimated uncertainty bound;
- monotonic elapsed-time evidence used to age a previously obtained UTC reference, if supported;
- a clear UNKNOWN state when clock evidence is absent, stale beyond approved limits, discontinuous, or contradictory.

**Owner decision still required:** the accepted UTC reference sources, maximum age, maximum uncertainty, behavior after host restart/suspend, and any permitted grace interval are not selected here. They must be specified before runtime implementation. No numeric tolerance or grace duration is assumed by this proposal.

If the UTC reference uncertainty interval overlaps a Broker Profile validity boundary, dataset coverage boundary, or other hard validity boundary such that validity cannot be proven, the result MUST be UNKNOWN. The runtime MUST NOT round uncertainty toward the favorable side or silently assume the profile/dataset remains valid.

### 24.5 Offline cache and last-known-good behavior

Offline operation MAY continue to use a locally cached dataset only when that exact immutable dataset has previously passed complete integrity, authenticity, schema, and semantic validation and remains eligible under Sections 24.2–24.4.

The proposed last-known-good rules are:
- Keep the active validated dataset immutable; never edit it in place.
- A newly downloaded or copied candidate MUST be validated completely before it can replace the active reference.
- Failed, partial, unsigned, untrusted, revoked, mismatched, or incomplete candidates MUST NOT replace the active dataset.
- If synchronization is unavailable, the EA MAY continue using the last-known-good dataset only while its integrity/trust state, dataset coverage, Broker Profile validity, and trusted UTC evidence remain VALID.
- A newer release being unavailable MUST NOT by itself invalidate a still-valid pinned dataset.
- If the last-known-good dataset or profile cannot be proven valid, do not fall back to an older, different, or unpinned dataset automatically.
- Activation and rollback remain atomic and must preserve the exact dataset/profile binding. Rollback is permitted only to a previously validated, non-revoked dataset that is still compatible with the profile and within all applicable validity boundaries.

Cache presence is not proof of validity. A file that exists on disk but has not passed validation, or whose signature/key trust can no longer be established, MUST be treated as unavailable.

### 24.6 Revocation and trust changes

Explicit revocation takes precedence over ordinary cache availability and last-known-good status.

The runtime/release control design MUST distinguish at least:
- dataset release revoked;
- signing key revoked or no longer trusted;
- Broker Profile revoked;
- dataset/schema/runtime incompatibility;
- temporary synchronization or evidence unavailability.

A revoked dataset or a dataset signed by a revoked/untrusted key MUST NOT be used for new timezone-dependent exposure decisions, even if its local bytes and SHA-256 digest remain unchanged. A key rotation MUST use the explicit DG-O07 trust-registry process; it MUST NOT silently reinterpret old signatures as signed by a new key.

**Owner decision still required:** how revocation information is delivered and authenticated during offline operation, how quickly it must be applied, and what local persistence/rollback protections are required. The proposal does not authorize a network transport, remote service, DLL, executable, or other new runtime dependency.

If revocation status cannot be checked while offline, the policy must distinguish a previously trusted cached state from a known revocation. The implementation MUST NOT claim real-time revocation awareness without an authenticated mechanism and bounded freshness evidence.

### 24.7 Fail-closed behavior and existing exposure

When any required validity dimension is INVALID, CONFLICT, or UNKNOWN, the proposed behavior is:

1. Block new exposure decisions that depend on the invalid/unknown timezone or Broker Profile evidence.
2. Block pending-order fills that could create new exposure under the affected profile; cancel or otherwise neutralize affected pending orders only through the separately approved ownership-safe order-management rules.
3. Do not infer UTC offsets, DST state, session boundaries, rollover times, or weekly-close times from stale/expired/unknown evidence.
4. Do not silently switch dataset versions or Broker Profiles.
5. Emit a diagnostic identifying the failed validity dimension, exact dataset/profile identity, and reason classification without exposing credentials or account secrets.

For already-open positions, dataset/profile expiry or loss of timezone evidence MUST NOT itself authorize an unsafe close, modification, reversal, or aggregate action. Preserve existing broker-side protective orders and continue only those position-management actions whose inputs and ownership are independently valid. Any management action that requires unavailable timezone/session evidence must be withheld or handled according to its separately approved fail-safe contract. Escalate the condition for operator/Owner intervention.

This section does not alter F-01 ownership protections, F-02 lifecycle P/L rules, G-21 weekly interruption policy, or any strategy/risk behavior. It only proposes the timezone-evidence availability boundary. Exact pending-order handling and any emergency action remain subject to the existing ownership-safe contracts and explicit Owner decisions.

### 24.8 Recovery and revalidation

Recovery from UNKNOWN/INVALID validity state MUST require positive evidence; elapsed time or reconnection alone is insufficient.

The proposed recovery sequence is:
1. Obtain or select an exact immutable dataset version and its complete artifact set.
2. Verify source/version identity, manifest, digests, signature, trusted key status, schema, and semantic invariants.
3. Verify the exact Broker Profile binding, approval status, validity interval, and server-time convention.
4. Establish a sufficiently trustworthy UTC reference under the yet-to-be-approved clock policy.
5. Verify that required conversion instants are inside declared coverage.
6. Activate the dataset/profile reference atomically under the separately approved runtime activation design.
7. Re-enable dependent decisions only after all required dimensions report VALID.

No partial recovery is permitted. A valid dataset with an invalid profile, or a valid profile with an invalid/unavailable dataset, remains unusable for dependent decisions.

### 24.9 Required acceptance evidence for DG-O11

Before DG-O11 can be marked accepted, provide at minimum:

1. A field-level schema and normative semantics for dataset validity, Profile validity, and any approved expiry/revocation metadata.
2. Tests proving a newer tzdb release does not automatically invalidate an older otherwise-valid pinned dataset.
3. Tests proving coverage is half-open and conversion at/after `coverage_end_utc` returns UNKNOWN without extrapolation.
4. Positive and negative tests for Profile `valid_from_utc` and `valid_until_utc` boundaries.
5. Tests for dataset/profile version and digest mismatch, unsupported schema, missing identity, and invalid Profile binding.
6. Signature verification tests for trusted, unknown, revoked, and rotated keys, including offline cached artifacts.
7. Clock-source tests for valid, stale, missing, discontinuous, contradictory, and uncertainty-overlapping-boundary states.
8. Offline-cache tests for valid last-known-good use, corrupt cache, partial candidate, failed update, revoked release, and unavailable revocation evidence.
9. Atomic activation/rollback tests proving no partially validated artifact becomes active and no incompatible rollback is accepted.
10. Fail-closed tests proving new exposure and affected pending fills are blocked when required timezone evidence is UNKNOWN/INVALID.
11. Tests proving open-position protective management and F-01 ownership safeguards are not bypassed by dataset/profile expiry.
12. Recovery tests proving reconnection or file presence alone does not restore VALID status.
13. Diagnostics and audit evidence identifying the failed validity dimension without leaking secrets.
14. A scope/diff audit confirming DG-O11 does not alter DG-O01 through DG-O10, G-01…G-30, strategy, parameters, CSV schema, EA source, Broker Profile production values, or Strategy Tester baselines.

### 24.10 Formal Owner decision record

- **Decision ID:** DG-O11
- **Decision date:** 2026-12-26
- **Authority:** Project Owner
- **Decision:** **APPROVED — entire recommendation**
- **Owner note:** Tidak ada.

The Project Owner approves the complete validity and expiry policy in Sections 24.1–24.9 without modification. This approval includes the separation of dataset, coverage, Broker Profile, trusted UTC, and revocation validity; no automatic wall-clock expiry for immutable dataset releases; explicit Broker Profile validity intervals; fail-closed handling of unprovable clock/validity evidence; offline last-known-good restrictions; revocation precedence; protection of existing exposure under ownership-safe rules; and the recovery sequence.

The acceptance evidence in Section 24.9 remains mandatory. This policy approval does not itself establish runtime implementation acceptance, dataset release eligibility, runtime compatibility, Broker Profile acceptance, or B1 acceptance. Each required evidence item must be produced and reviewed at its applicable implementation gate.

**Implementation boundary:** DG-O11 approval establishes the validity/expiry policy only. It does not authorize generator implementation, runtime validity/expiry code, cache/revocation transport, signature-verifier changes, dataset publication, activation/rollback implementation, Broker Profile changes, Strategy Tester baseline changes, or broker deployment. Those activities remain subject to separate implementation authorization and their applicable acceptance gates. DG-O01 through DG-O10 remain unchanged.



## 25. Owner-approved runtime packaging boundary — DG-O12

**Status:** OWNER-APPROVED  
**Recorded:** 2026-12-26  
**Decision authority:** Project Owner

### 25.1 Purpose and scope

Define the boundary between an immutable timezone dataset release, its distribution/runtime package, Strategy Tester fixture pinning, and the MQL5 runtime-loader handoff.

DG-O12 is a packaging and interface policy. It does not implement a loader, choose a production filesystem path, approve a Broker Profile, create or sign a dataset release, or activate a dataset.

This proposal MUST preserve the Owner-approved contracts in DG-O05 through DG-O11. It MUST NOT change timezone semantics, dataset bytes, manifest/signature bytes, schema identifiers, dataset-version grammar, broker mapping, trading schedules, strategy, parameters, or CSV schema.

### 25.2 Canonical package form

**Proposed recommendation: use the immutable version-scoped directory itself as the v1 runtime package. Do not introduce a ZIP, TAR, installer, executable, or other wrapper archive as a required v1 runtime format.**

The package directory MUST have this exact structure:

    <runtime-package-root>/
      <dataset_version>/
        timezone-transitions-v1.csv
        timezone-manifest-v1.csv
        timezone-manifest-v1.sig

The directory name MUST equal the exact `dataset_version` in the manifest. The package MUST contain exactly the three DG-O08 files, with their canonical filenames and byte-for-byte contents preserved. The package MUST NOT contain a mutable `latest` alias, active pointer, alternate copy, extracted temporary file, profile file, trust registry, executable, or unrelated payload inside the version directory.

The canonical repository release remains `timezone-datasets/<dataset_version>/`. A runtime package is a byte-preserving distribution copy of that canonical directory, not a second authority or a regenerated dataset. Its three files MUST match the canonical release byte-for-byte. Any future archive or installer wrapper would be an optional transport envelope only; it MUST NOT replace this directory contract or change the three inner artifact bytes. Introducing a mandatory archive format requires a separately versioned and reviewed packaging contract.

### 25.3 Package identity and integrity

A package MUST be identified by the exact immutable `dataset_version`; a release label, tzdb release name, directory timestamp, or `latest` reference is insufficient.

Before a package is accepted for runtime use, the consumer MUST:
1. Resolve one explicit dataset-version directory under the configured package root.
2. Reject path traversal, absolute manifest paths, symlinks or redirections that escape the selected version directory, ambiguous duplicate files, missing files, and unexpected files within the version directory.
3. Require the exact three DG-O08 filenames and verify that the directory name matches the manifest `dataset_version`.
4. Verify the manifest's canonical byte representation and schema identity under DG-O06.
5. Verify the detached Ed25519 signature over the exact canonical manifest bytes under DG-O07, using the approved trusted-key registry and explicit key ID.
6. Verify the transition-data SHA-256 and byte length against the manifest, and verify all DG-O05/DG-O06 cross-artifact counts, identities, ordering, and semantic invariants.
7. Compare the resulting identities against the expected pin supplied by the consuming context (Strategy Tester fixture or approved runtime/Profile selection).
8. Complete all validation before exposing parsed transition data to conversion logic.

Any missing, extra, mismatched, malformed, unsigned, untrusted, revoked, incompatible, or partially copied artifact MUST produce an explicit INVALID/UNKNOWN result and MUST NOT be accepted as a usable package. There is no unsigned fallback, digest-only acceptance, silent version substitution, or best-effort schema downgrade.

A byte-preserving package-copy operation MUST verify source and destination identities after copying. A partial copy MUST remain an inactive candidate and MUST NOT be mistaken for an installed or active package.

### 25.4 Runtime package location and isolation

The package root MUST be an explicitly configured, application-controlled location that the runtime loader can access in both normal terminal execution and Strategy Tester execution. The exact operating-system path, MT5 terminal data-folder mapping, deployment automation, and access-control mechanism remain implementation details and MUST be proven on supported MT5 environments before runtime acceptance.

The loader MUST resolve files only beneath the explicitly selected package root and exact dataset-version directory. It MUST NOT search arbitrary directories, use the host operating-system timezone database, fetch files from the network, invoke a shell command, or load a DLL/executable to obtain timezone data under this DG-O12 proposal.

Canonical repository artifacts, staged package candidates, installed immutable package versions, and the mutable active-version selection MUST remain separate:
- repository artifacts are the reviewed canonical release source;
- staging is temporary and isolated;
- installed package version directories are immutable byte-preserving copies;
- active-version selection is a separate control record and MUST NOT be stored inside an immutable dataset directory.

Installing a new package MUST NOT overwrite or mutate an existing version directory. A package with an existing version identifier but different bytes is a hard collision and MUST be rejected. Activation/rollback remains governed by DG-O08 and DG-O11 and must switch only an eligible reference after full validation; it must not rewrite package contents.

### 25.5 Strategy Tester exact pin and preflight

Every Strategy Tester fixture, optimization/replay job, or historical validation record that depends on timezone conversion MUST carry an explicit package pin containing, at minimum:

- exact `dataset_version`;
- exact manifest SHA-256;
- exact transition-data SHA-256 and byte length;
- exact signature-file SHA-256 or equivalent immutable signature-byte identity;
- manifest and transition-data schema identifiers/versions;
- signing key ID and expected signature-verification status;
- trust-registry version/snapshot identity;
- relevant Broker Profile ID/revision and its exact dataset/timezone mapping identity.

The Strategy Tester MUST resolve the exact pinned version and verify all pinned identities before a test begins. A missing package, mismatched digest, unsupported schema, invalid signature/trust state, revoked version/key, or invalid Profile binding MUST fail preflight with an explicit diagnostic. It MUST NOT substitute another dataset, resolve `latest`, use whichever version happens to be active, or continue with a host-local timezone fallback.

The fixture's expected pin is authoritative for that test run. A mutable active-version pointer MUST NOT override or rewrite the fixture pin. Historical test fixtures and package references MUST remain reproducible under DG-O09 retention and DG-O08 immutable-version rules.

### 25.6 Runtime-loader handoff contract

The runtime loader MUST receive an explicit selection context from its caller. The context MUST identify:
- the exact package root and `dataset_version` to load;
- the expected manifest/data/signature identities required by the caller;
- the supported manifest/data schema pairing;
- the trust-registry identity used for signature verification; and
- the source of the selection (Strategy Tester fixture or approved runtime selection), so diagnostics can distinguish test pinning from live runtime selection.

The loader MUST NOT infer the dataset version from broker name, server name, symbol, current offset, host timezone, directory enumeration order, modification time, or a mutable `latest` alias.

On success, the loader may expose an immutable validated dataset handle containing the exact dataset and schema identities, verified artifact digests, trust/signature result, coverage interval, and an explicit VALID status. Conversion code MUST consume this validated handle rather than reopen arbitrary files or resolve a different version independently.

On failure, the loader MUST return a typed failure classification that preserves the DG-O11 validity dimensions (artifact integrity/authenticity, identity/schema compatibility, coverage, Profile binding, trusted UTC evidence, and revocation/operational status). It MUST NOT return a partially initialized handle or a plausible default offset.

The exact MQL5 function signatures, data structures, error-code enumeration, memory ownership, file-handle lifetime, concurrency behavior, and reload interface remain implementation design items. They require a separately reviewed runtime-loader contract before coding.

### 25.7 Separation from Broker Profile and trust data

The timezone dataset package MUST contain timezone transition data and its DG-O06 manifest and DG-O07 signature only. Broker Profile records, broker/server identity mappings, timestamp-convention rules, session schedules, rollover/weekly-close policies, trusted UTC source state, revocation state, and public-key trust-registry contents MUST remain separate controlled inputs.

A Broker Profile MUST explicitly bind to the exact immutable `dataset_version` and expected artifact identity under DG-O08/DG-O11. The loader MUST validate that binding; possession of a valid dataset package MUST NOT be treated as evidence that the broker uses the packaged zone or that the broker timestamp is UTC.

A fixed-offset Profile remains a separately approved policy and MUST NOT be packaged as, or inferred from, an IANA timezone dataset. Profile validity, trusted UTC, and revocation checks remain separate validity dimensions and MUST NOT be collapsed into package-integrity success.

### 25.8 Offline, cache, activation, and recovery boundary

A previously installed package MAY be used offline only when the exact package has already passed complete validation and all applicable DG-O11 conditions remain VALID. The runtime MUST NOT treat directory presence, a previous successful file open, or a cached parsed offset as sufficient proof of current eligibility.

No automatic fallback to another dataset version is permitted. A candidate package MUST be fully copied and validated before it can become eligible for activation. A failed candidate MUST leave the currently selected eligible package untouched. Revocation and signing-key trust changes override ordinary cache availability as specified in DG-O11.

If the selected package becomes unavailable, corrupt, incompatible, revoked, outside coverage, or otherwise unprovable, timezone-dependent new exposure decisions and affected pending fills MUST fail closed under DG-O11. Existing-position handling remains subject to the independently approved F-01/F-02/G-21 and ownership-safe contracts; package failure does not authorize unsafe close, modify, reverse, or aggregate actions.

Recovery requires positive revalidation of the exact package, trust state, Profile binding, and trusted UTC evidence. Reconnection, recopying files, or finding another version on disk does not by itself restore VALID status.

### 25.9 Explicitly excluded capabilities

This proposal does not authorize:
- network download, automatic update, remote package registry, or runtime transport;
- ZIP/TAR extraction, installer, self-updater, or package manager implementation;
- DLL, external executable, shell process, or new runtime dependency;
- private-key storage, signing service, or signing inside the EA/terminal/Strategy Tester;
- runtime mutation of canonical or installed immutable dataset directories;
- automatic dataset selection, silent version upgrade/downgrade, or unpinned fallback;
- Broker Profile production values or broker-specific deployment;
- Strategy Tester fixture/baseline mutation;
- activation, rollback, cache, or revocation implementation;
- changes to EA source, strategy, parameters, parameter hash, CSV schema, or existing approved governance decisions.

Any excluded capability requires its own explicit design, security review, authorization, and acceptance evidence before implementation.

### 25.10 Acceptance evidence required for DG-O12

Before DG-O12 can be marked accepted, provide at minimum:

1. A reviewed runtime package layout and exact three-file membership test.
2. Evidence that packaged artifact bytes match the canonical immutable repository release byte-for-byte.
3. Positive and negative tests for directory/version/manifest identity matching and rejection of extra, missing, duplicate, redirected, or path-escaping files.
4. Tests proving manifest canonicalization and Ed25519 verification use the exact canonical manifest bytes and approved key-registry identity.
5. Tests for transition-data digest, byte length, schema, count, ordering, semantic, and cross-artifact mismatch rejection.
6. Tests proving package-copy interruption or partial installation cannot become eligible or active.
7. Collision tests proving an existing immutable version directory cannot be overwritten or mixed with another release.
8. Strategy Tester preflight evidence proving exact dataset, manifest, data, signature, schema, trust-registry, and Profile identities are pinned and verified.
9. Negative Strategy Tester tests proving missing, invalid, revoked, or mismatched pins fail without latest-version, active-pointer, host-timezone, or alternate-dataset fallback.
10. Runtime-loader contract and tests proving the caller supplies an explicit selection context and the loader exposes only a fully validated immutable handle.
11. Tests proving loader failure returns a typed, dimension-specific result and never a default or partially initialized offset.
12. Isolation evidence showing canonical repository, staging, installed package versions, and mutable active selection cannot overwrite or contaminate one another.
13. Offline/cache/revocation/recovery tests consistent with DG-O11, including eligible last-known-good use and rejection of revoked or unprovable packages.
14. MT5 terminal and Strategy Tester environment evidence for package-root accessibility and deterministic resolution on every supported platform/configuration.
15. A scope/diff audit confirming DG-O12 does not alter DG-O01 through DG-O11, G-01…G-30, strategy, parameters, parameter hash, CSV schema, Broker Profile production values, or existing Strategy Tester baselines.

### 25.11 Formal Owner decision record

- **Decision ID:** DG-O12
- **Decision date:** 2026-12-26
- **Authority:** Project Owner
- **Decision:** **APPROVED — entire recommendation**
- **Owner note:** Tidak ada.

The Project Owner approves the complete runtime packaging boundary policy in Sections 25.1–25.10 without modification. This approval includes the immutable three-file version-scoped directory package; byte-preserving package identity and integrity validation; explicit package-root isolation; exact-version and exact-digest Strategy Tester preflight; caller-supplied runtime-loader selection context and validated immutable dataset handle; separation from Broker Profile and trust/revocation data; offline/cache/recovery restrictions consistent with DG-O11; and the explicit exclusions and acceptance evidence defined in this section.

The acceptance evidence in Section 25.10 remains mandatory. This policy approval does not itself establish package implementation acceptance, runtime-loader acceptance, Strategy Tester acceptance, release eligibility, Broker Profile acceptance, or B1 acceptance. Each required evidence item must be produced and reviewed at its applicable implementation gate.

**Implementation boundary:** DG-O12 approval establishes the runtime packaging and loader-handoff policy only. It does not authorize package generation, signing, release publication, installation, runtime-loader implementation, Strategy Tester baseline changes, activation/rollback implementation, Broker Profile changes, or broker deployment. Those activities remain subject to separate implementation authorization and their applicable acceptance gates. DG-O01 through DG-O11 remain unchanged.

## 26. Owner-approved runtime loader contract — DG-O13

**Status:** PROPOSED — OWNER DECISION REQUIRED  
**Recorded:** 2026-12-26  
**Decision authority:** Project Owner

### 26.1 Purpose and boundary

DG-O13 defines the contract between the caller that selects a timezone package, the MQL5 runtime loader, the validated immutable dataset handle, and timezone conversion consumers.

The contract MUST preserve DG-O05 through DG-O12. It MUST NOT change dataset bytes, manifest/signature serialization, dataset-version grammar, coverage, broker mapping, timestamp convention, trading schedules, strategy, parameters, parameter hash, CSV schema, or F-01/F-02/G-21 safeguards.

The loader validates and loads one explicitly selected package. It does not discover a broker timezone, decide whether a broker timestamp represents UTC, resolve a Broker Profile from a broker label, obtain trusted UTC, manage revocation distribution, or activate/roll back a dataset. Those remain separate governed inputs/services under DG-O11/DG-O12.

A successfully loaded dataset is necessary but not sufficient for a timezone-dependent trading decision. Profile validity, trusted UTC, revocation/operational status, timestamp convention and trading gates remain separate.

### 26.2 Contract participants

1. **Selection caller:** supplies the explicit package-selection context and exact expected identities from an approved runtime selection or Strategy Tester fixture. It never asks the loader to guess a version.
2. **Package loader:** validates package structure, manifest, signature-verification evidence, transition data, cross-artifact consistency, coverage metadata and caller pins before constructing a usable handle.
3. **Signature-verification provider:** verifies the detached Ed25519 signature over exact canonical manifest bytes against the supplied trusted-key registry snapshot. Its implementation/platform support is a separate security gate; native MQL5 Ed25519 support MUST NOT be assumed.
4. **Conversion consumer:** accepts only a successfully validated immutable handle and explicit conversion inputs. It MUST NOT reopen files, resolve another version or use an unvalidated offset cache.

The loader MUST NOT absorb Broker Profile resolution, trusted-UTC acquisition, revocation distribution, active-version selection or strategy/risk decisions.

### 26.3 Public interface shape

The following are logical interface operations, not approved source code or frozen compiler-level signatures. Exact declarations, parameter passing, ownership syntax and supported-build compatibility require a reviewed implementation design.

The public contract SHOULD provide operations equivalent to:

- TimezoneLoadPackage(selection_context, trust_context, out_handle, out_status)
- TimezoneReleaseHandle(handle)
- TimezoneGetDatasetIdentity(handle, out_identity, out_status)
- TimezoneGetOffsetAtUtc(handle, zone_id, utc_epoch, out_offset_seconds, out_status)
- TimezoneUtcToLocal(handle, zone_id, utc_epoch, out_local_epoch, out_offset_seconds, out_status)
- TimezoneLocalToUtcCandidates(handle, zone_id, local_epoch, out_candidates, out_count, out_status)

Requirements:

- Load is all-or-nothing. On failure, no usable handle is returned.
- Every dataset-consuming operation receives the validated handle explicitly. An implicit global default/current timezone is prohibited.
- The handle binds to one exact dataset version, manifest identity, transition-data identity, schema pairing, coverage interval and verified trust result.
- Release frees resources owned by that handle only. It MUST NOT delete/rewrite package files or mutate global selection state.
- Identity inspection returns the identity bound into the handle, not a fresh read of mutable external files.
- Numeric outputs are valid only when the returned status explicitly indicates success.
- Consumers cannot mutate internal transition arrays or bypass validation.
- If MQL5 cannot safely enforce opaque immutable handles, the implementation design must document and test an equivalent encapsulation.

### 26.4 Explicit selection context and exact pin

Before loading, the caller MUST supply:

- explicit application-controlled package root;
- exact dataset_version;
- expected manifest SHA-256;
- expected transition-data SHA-256 and byte length;
- expected signature-file byte identity (SHA-256 or equivalent exact immutable identity);
- expected manifest and transition-data schema identifiers/versions;
- trust-registry snapshot/version identity;
- selection source: STRATEGY_TESTER_PIN or APPROVED_RUNTIME_SELECTION;
- relevant Profile ID/revision and expected dataset-binding identity when loading for a Profile-bound operation.

The trust context MUST provide the exact approved public-key registry snapshot or immutable registry identity, applicable revocation status/evidence, and verifier-provider identity/version. The loader MUST NOT substitute a different trust snapshot.

The loader independently compares every supplied expected identity with the package and verified artifacts. A caller pin is a value to check, not proof of authenticity. Missing or malformed selection context is rejected.

The loader MUST NOT infer a dataset from broker/server name, symbol, account number, current offset, host timezone, modification time, directory enumeration order, a latest alias, or whichever package happens to exist.

### 26.5 Typed status and error taxonomy

The interface MUST distinguish successful loading from failures in each DG-O11 validity dimension. Proposed loader status families:

| Status family | Meaning | Required handling |
|---|---|---|
| TZL_VALID | Exact package and all loader-owned checks passed | Handle may be used subject to separate Profile/UTC/operational checks |
| TZL_UNKNOWN_SELECTION | Selection or required evidence absent/indeterminate | No handle; fail closed |
| TZL_INVALID_SELECTION | Malformed/inconsistent selection context | No handle; configuration fault |
| TZL_PACKAGE_IO_ERROR | File unavailable, unreadable, truncated or read failure | No handle; no fallback |
| TZL_PACKAGE_LAYOUT_ERROR | Missing, extra, duplicate, redirected or escaping content | Reject package |
| TZL_MANIFEST_INVALID | Manifest encoding, records, canonicalization, schema or semantics invalid | No handle |
| TZL_SIGNATURE_INVALID | Signature malformed or cryptographically invalid | No handle |
| TZL_TRUST_UNKNOWN | Registry, verifier, revocation or trust evidence unavailable/indeterminate | No handle |
| TZL_TRUST_REJECTED | Unknown, revoked, disallowed or untrusted key/signature | No handle |
| TZL_IDENTITY_MISMATCH | Version, digest, length, schema or caller pin mismatch | No handle |
| TZL_DATA_INVALID | Transition lexical, structural, ordering, range or semantic failure | No handle |
| TZL_COVERAGE_INVALID | Coverage metadata or consistency invalid | No handle |
| TZL_RESOURCE_LIMIT | File, record, count or memory bound exceeded | No handle |
| TZL_INTERNAL_ERROR | Unexpected failure without a safe classification | No handle; fail closed |

Conversion status MUST separately distinguish valid result, out-of-coverage, unsupported zone/alias, invalid input, skipped local time (zero candidates), ambiguous local time (multiple candidates), and handle/internal error.

Exact numeric enum values and final symbols remain implementation details. They MUST be stable within the declared interface version and covered by exhaustive tests. A generic false return or zero offset MUST NOT erase the failure category. Output parameters MUST have documented safe sentinel values on failure and MUST NOT be consumed as valid data.

The loader reports only dimensions it can establish. It MUST NOT report Profile or trusted-UTC validity merely because package loading succeeded.

### 26.6 Mandatory validation order

Validation MUST be deterministic. Parsed transition data MUST NOT be exposed before all checks succeed:

1. Validate caller context, required fields, digest syntax, selection source and supported schema pairing.
2. Resolve explicit package root/version directory using path-safe operations; enforce containment and reject traversal, absolute escapes, redirection/symlink escape, ambiguous duplicates and missing files.
3. Enforce DG-O12 exact three-file membership, canonical filenames and directory/manifest dataset_version equality.
4. Read manifest raw bytes with bounded I/O. Validate ASCII-subset UTF-8, no BOM, exact CRLF termination, no blank records, forbidden whitespace/quoting, exact field counts, canonical order and schema grammar.
5. Verify exact canonical manifest bytes against caller's expected manifest identity.
6. Invoke the approved signature-verification provider on those exact bytes and exact trust-registry snapshot. Require verified, trusted and non-revoked result. No normalization, reserialization, or digest-only fallback.
7. Parse/validate manifest metadata, version, schema pairing, coverage, counts, filenames, byte lengths and declared digests. Reject unsupported schemas without downgrade.
8. Read transition bytes with bounded I/O; verify exact byte length and SHA-256 before accepting parsed records.
9. Strictly parse all Z/L/T records under DG-O05, including encoding, CRLF, field counts, canonical integers, group/order, uniqueness and integer ranges.
10. Validate cross-artifact identities and semantics: one baseline per canonical zone; aliases resolve to included canonical targets; transitions reference canonical zones; epochs strictly increase; before-offset continuity holds; counts match; records fit coverage.
11. Recheck caller pins against fully parsed identity and construct the immutable handle only after every check succeeds.
12. Return TZL_VALID with completed handle, or a typed failure with no handle.

Checks requiring trusted UTC or current revocation evidence MUST receive that evidence from the relevant provider. The loader MUST NOT manufacture it from host/broker clocks, file timestamps or network state. Freshness/uncertainty thresholds remain governed by DG-O11 and must be specified before implementation.

### 26.7 Strict parser, bounds and memory safety

Package files are untrusted input even when local.

- Validate raw bytes before permissive text/numeric conversion.
- Reject BOM, non-ASCII bytes, LF-only/mixed endings, missing final CRLF, blank/comment records, quoted fields, embedded delimiters/newlines, extra fields, surrounding whitespace, malformed integers, overflow and truncation.
- Prove complete numeric-token consumption and range validity before assigning MQL5 integer values.
- Enforce explicit upper bounds for manifest/data bytes, zones, aliases, transitions, per-zone transitions, path/token lengths and total parsed memory before allocation.
- Define limits in a versioned runtime-limits contract and demonstrate they accommodate the complete DG-O04 inventory and all generated transitions across approved coverage. Do not guess limits from small fixtures.
- Check arithmetic/allocation multiplication, epoch arithmetic and offset addition for overflow.
- Parsing is all-or-nothing. Discard partial arrays on failure; never expose them through a handle.
- Reject duplicate/noncanonical ordering rather than silently sorting, deduplicating or repairing.
- Never normalize line endings, re-encode bytes, trim fields or rewrite package files.

Exact file-read strategy and numeric bounds remain OPEN implementation-design items. They require measured inventory sizes, target-terminal memory evidence and adversarial fixture tests before coding.

### 26.8 Immutable handle lifecycle and resource ownership

A successfully created handle MUST remain immutable. Bound identity and parsed records cannot change during its lifetime.

Lifecycle:

1. Caller constructs explicit selection and trust contexts.
2. Loader creates private candidate state and validates package bytes.
3. Loader destroys candidate on failure or publishes one fully validated handle on success.
4. Consumers use the handle for identity queries and conversion.
5. Caller stops issuing operations and releases the handle when no longer needed.
6. A new dataset selection creates a separate handle; it MUST NOT mutate an existing handle in place.

No operation may replace data behind a handle while a consumer is using it. Dataset switching must be coordinated outside this loader contract. DG-O13 does not authorize activation/rollback or define the active-pointer mechanism.

The implementation MUST document whether handles are value objects, class instances, reference-counted resources or another MQL5-safe representation. Tests must cover double release, use-after-release, stale references, alias mutation, resource leaks and repeated load/release/failure cycles.

### 26.9 UTC lookup and local-time conversion

Lookup MUST enforce the DG-O05/DG-O11 half-open interval:

coverage_start_utc <= utc_epoch < coverage_end_utc

The baseline Z offset applies from coverage start until the first transition. A transition at epoch T applies its after-offset for all utc_epoch >= T. At the exact transition instant, return the after-offset. At or after coverage_end_utc, return out-of-coverage/UNKNOWN; never extrapolate or reuse the final offset.

Lookup SHOULD use deterministic binary search over each zone's strictly increasing transition sequence after zone and coverage checks. Tests MUST prove behavior at coverage boundaries and immediately before/at/after transitions. Host timezone APIs are prohibited.

UTC-to-local computes local_epoch = utc_epoch + offset_seconds only after checked arithmetic. It is valid only for an in-coverage UTC instant and an identifier resolved through the explicit alias map.

Local-to-UTC MUST identify every candidate u satisfying local_epoch = u + offset(u) within coverage:
- zero candidates: skipped/nonexistent local wall time;
- exactly one: unique conversion;
- more than one: ambiguous/repeated local wall time.

Never select earlier/later occurrence by default, infer a DST fold or prefer standard/daylight time. Return all candidates within explicitly bounded capacity or a typed capacity/ambiguity error. Any event-evidence disambiguation belongs to a separately approved consuming policy, not the loader.

Alias lookup MUST preserve the caller's original identifier for diagnostics while resolving only through exact alias records. Unknown IDs return unsupported-zone status. No geographic, abbreviation, Windows-ID, broker-label or host-timezone fallback is permitted.

### 26.10 Diagnostics and auditability

Diagnostics MUST be deterministic, actionable and safe. They SHOULD include loader/interface version, requested dataset version and selection source, expected/observed artifact identities, schema pairing, coverage, typed status/error code, failing validation stage and relevant zone/record/transition epoch, plus trust-registry/verifier identity and outcome without exposing private material.

Do not log credentials, private keys, authentication tokens or unrelated personal/account information. Do not imply that a dataset is authentic, current, Profile-valid or safe for exposure when the corresponding dimension is UNKNOWN/INVALID.

Distinguish package read/parse failure from Profile mismatch, trusted-UTC failure and revocation failure. Never collapse these into a plausible offset or generic success.

### 26.11 Fail-closed trading integration

If loading or a required loader-owned validation returns INVALID, UNKNOWN or CONFLICT, timezone-dependent new exposure MUST be blocked and affected pending fills remain blocked under DG-O11/G-21. The loader itself MUST NOT authorize an order or cancel/close/modify a position.

A valid handle alone does not authorize exposure. The caller must also establish valid Profile binding, trusted UTC, operational/revocation status, timestamp convention, schedule and all other applicable gates.

Loader failure MUST NOT trigger unsafe close, modify, reverse or aggregate actions on open positions. Existing-position management remains under F-01/F-02/G-21 and ownership-safe protections.

Recovery requires revalidation of the exact package and all separate DG-O11/Profile/trusted-UTC conditions. File presence, restart, reconnection or parsing another dataset does not restore eligibility.

### 26.12 Concurrency, reload and Strategy Tester determinism

Load MUST be deterministic for identical package bytes, caller pins, trust snapshot, verifier identity and runtime implementation version. It MUST NOT depend on directory enumeration order, modification time, active-pointer races, host timezone, broker label or prior in-memory state.

The implementation MUST document MQL5 event/callback assumptions and prove safe behavior around initialization, timer, tick, deinitialization and Strategy Tester callbacks. If the target runtime does not support parallel access, re-entrant or stale-handle use across callbacks must still be prevented.

Strategy Tester MUST use the exact fixture pin under DG-O12, never the live active selection or another package. Identical pins and bytes must produce identical identity/conversion results on the same supported runtime build.

Reload creates a new candidate handle and MUST NOT mutate the existing handle or silently change the version observed by an in-flight consumer. Atomic activation/rollback remains outside DG-O13.

### 26.13 Ed25519 verifier and MT5 platform proof gate

DG-O07 requires detached Ed25519 verification. Native MQL5 support MUST NOT be assumed.

Before loader implementation acceptance, provide a reviewed verifier design identifying exact supported MT5 terminal/MetaEditor builds, platform/runtime assumptions, verifier implementation and immutable source/version identity, key/signature byte representation, test-vector conventions, valid/invalid/malformed/unknown/revoked/rotated-key behavior, trust snapshot binding, error propagation, memory/performance/failure behavior, security review and independent vectors.

DG-O13 authorizes no DLL, external executable, shell process, network verifier or other external runtime component. If native supported capabilities cannot provide a proven verifier, stop at the design gate and submit a separate Owner decision covering the component, attack surface, deployment, trust/signing, platform support and acceptance tests. Never weaken signature requirements or fall back to digest-only acceptance.

### 26.14 Required implementation and platform evidence

Before DG-O13 can be marked accepted, provide at minimum:

1. Frozen public MQL5 interface declarations and documented interface/version compatibility.
2. Complete selection-context schema and missing/malformed/mismatched/unsupported-pin tests.
3. Typed loader/conversion statuses and exhaustive status-path tests.
4. Validation-order tests proving no parsed data/handle is exposed before all checks pass.
5. Package membership, path containment, traversal, redirection, missing/extra/duplicate file and version-directory mismatch tests.
6. Raw-byte parser tests for BOM, non-ASCII, CRLF/LF/mixed endings, missing final CRLF, blank records, malformed/extra fields, whitespace, integer overflow, truncation and noncanonical order.
7. Cross-artifact tests for manifest/data/signature digests, lengths, schemas, counts, alias targets, baselines, transition continuity and coverage.
8. Signature-verifier tests for valid, invalid, malformed, unknown, revoked and rotated keys using exact DG-O07 semantics and pinned trust snapshot.
9. Explicit runtime resource limits with measured full-inventory size, peak-memory evidence, overflow and oversized-input tests.
10. Handle lifecycle tests for repeated load/release, partial failures, double release, stale handle, re-entrant callbacks, leaks and immutable identity.
11. UTC lookup boundary tests at coverage start/end and immediately before/at/after transitions, including non-hour and historical second-level offsets.
12. Local-time tests proving zero/one/multiple candidates are classified without default fold selection.
13. Alias/unsupported-zone tests proving explicit mapping and original-identifier diagnostics.
14. Strategy Tester tests proving exact fixture pinning, deterministic repeats and no active-pointer/latest/host-timezone fallback.
15. MT5 terminal and Strategy Tester evidence on every declared supported build/platform.
16. Fail-closed integration tests blocking timezone-dependent new exposure and affected pending fills without unsafe open-position actions or F-01/F-02/G-21 violations.
17. Diagnostics/security tests proving dimension-specific statuses and no credential/private-key leakage.
18. Independent verifier/loader attack-surface review and scope/diff audit proving no changes to DG-O01–DG-O12, G-01…G-30, strategy, parameters, parameter hash, CSV schema, Broker Profile production values or existing Strategy Tester baselines.

### 26.15 Explicitly excluded capabilities

This proposal does not authorize loader source/compilation, conversion implementation, selection/deployment of an Ed25519 verifier, DLL/executable/shell/network/new runtime dependency, dataset generation/signing/publication/installation/activation/rollback/update, trust-registry or revocation transport, Broker Profile production values/mappings/schedules, Strategy Tester fixture/baseline mutation, strategy/parameter/hash/CSV/EA source changes, or PR #8 changes.

Each excluded capability requires its own design, security review, authorization and acceptance evidence.

### 26.16 Formal Owner decision record

- **Decision ID:** DG-O13
- **Decision date:** 2026-12-26
- **Authority:** Project Owner
- **Decision:** **APPROVED — entire recommendation**
- **Owner note:** Tidak ada.

The Project Owner approves the complete proposed runtime-loader contract in Sections 26.1–26.15 without modification. This approval establishes policy and interface requirements only. It does not establish runtime implementation acceptance, verifier approval, package release eligibility, Broker Profile acceptance, Strategy Tester acceptance or B1 acceptance.

**Implementation boundary:** No loader source code, conversion implementation, verifier component, DLL/executable, dataset release, signing, publication, installation, activation/rollback, Profile change, Strategy Tester baseline change or broker deployment is authorized by this proposal. DG-O01 through DG-O12 remain unchanged.

## 27. Owner-approved Trusted UTC Provider Contract — DG-O14

**Status:** OWNER-APPROVED  
**Recorded:** 2026-12-26  
**Decision authority:** Project Owner  
**Decision:** APPROVED — entire recommendation  
**Owner note:** Tidak ada.

### 27.1 Purpose and scope

DG-O14 defines how GoldScalper EA obtains, validates, uses, and retains a trustworthy UTC reference. A timezone dataset describes UTC-to-zone offset rules; it does not establish that a current clock reading is UTC or that the reading is trustworthy.

DG-O14 MUST preserve DG-O11's separate validity dimensions and DG-O13's loader boundary. It MUST NOT change strategy, parameters, parameter hash, CSV schema, Broker Profile production values, schedule policy, or PR #8.

This approval establishes policy and interface requirements only. It does not select or deploy a production provider.

### 27.2 Separation of time sources and responsibilities

The design MUST distinguish:
- **Trusted UTC Provider:** supplies UTC estimates together with source identity and verifiable trust/quality evidence.
- **Monotonic clock:** measures elapsed time and supports age and discontinuity checks; it MUST NOT independently create UTC.
- **Broker server time:** broker-provided timestamp whose UTC interpretation is governed by a separately validated Broker Profile; it MUST NOT be presumed UTC.
- **Host system wall clock:** untrusted environmental information; it MUST NOT be promoted to Trusted UTC merely because it is available or appears plausible.
- **Timezone dataset:** maps UTC instants to zone offsets; it MUST NOT establish the current UTC instant.

No automatic provider selection or fallback based on broker name, location, current offset, host clock, installation order, or provider availability is permitted.

### 27.3 Provider identity and trust-policy binding

Every provider implementation used by the EA MUST expose an explicit identity comprising provider ID and revision; implementation version and immutable source/build identity; trust-model ID and trust-policy revision; supported platform and exact supported runtime/build scope; source/authority identity or identities; and approval/operational status.

The caller MUST select the provider explicitly through a versioned context. Unknown, unsupported, unapproved, mismatched, or indeterminate provider identity MUST produce UNKNOWN/INVALID status and MUST NOT yield a usable Trusted UTC snapshot. Provider identity and trust-policy identity MUST be bound into each snapshot. A provider MUST NOT silently change its source, trust model, or policy revision while retaining the same identity.

### 27.4 Immutable UTC snapshot contract

A provider snapshot MUST be immutable after publication and MUST carry, at minimum: provider ID/revision/implementation identity; trust-policy ID/revision; source ID and source timestamp/sequence evidence where available; estimated UTC instant in a precisely specified epoch/time scale and integer precision; declared timestamp resolution; uncertainty bound and units/interpretation; monotonic acquisition reference and monotonic clock identity/epoch; sequence identifier; source authentication and sample-integrity results; and provider health/trust status.

A bare UTC value, or a value with unknown source, precision, uncertainty, or trust state, MUST NOT be treated as VALID. The representation MUST define leap-second/time-scale handling, epoch, integer width, precision and overflow behavior before implementation. No implicit conversion or precision truncation is allowed.

The conceptual uncertainty interval is `utc_estimate ± uncertainty`. The provider MUST NOT report zero uncertainty merely because uncertainty is unavailable. Unknown uncertainty yields UNKNOWN/UNCERTAIN.

### 27.5 Freshness and sample-age validation

Sample age MUST be measured using a validated monotonic elapsed-time reference, not by subtracting host wall-clock readings.

The provider/consumer contract MUST distinguish FRESH, STALE, UNKNOWN, and DISCONTINUOUS states. FRESH means age satisfies approved policy; STALE means maximum permitted age is exceeded; UNKNOWN means age cannot be established; DISCONTINUOUS means the monotonic reference reset, jumped, or became unreliable.

Numeric thresholds remain OPEN for a later detailed engineering specification and MUST be supported by target-runtime measurements and risk analysis. They MUST NOT be guessed or silently defaulted. At minimum, the later specification must establish maximum sample age, maximum UTC uncertainty, source-disagreement tolerance, drift/discontinuity thresholds, and offline age limits.

A monotonic counter reset or identity change invalidates age continuity unless an independently reviewed and approved continuity mechanism proves otherwise.

### 27.6 UTC progression and discontinuity detection

The provider MUST detect or explicitly report unexplained UTC rollback or forward jump; UTC progression inconsistent with monotonic elapsed time beyond approved tolerance; monotonic reset, discontinuity, overflow, or loss of identity; duplicate, missing, or regressing sequence identifiers where sequence semantics are provided; contradictory consecutive samples; and source/provider changes without an approved trust transition.

A monotonic clock is evidence for elapsed duration only. It MUST NOT be used to extend a UTC estimate indefinitely after the trusted source becomes unavailable. Unexplained discontinuity MUST produce DISCONTINUOUS/UNKNOWN and prevent dependent time decisions until recovery evidence is validated.

### 27.7 Multiple-source consistency

If a provider uses multiple time sources, it MUST document each source identity, authentication, trust level, comparison method, permitted disagreement, source-selection rule, and behavior on source loss or conflict.

Majority vote, averaging, or selection of the source nearest the host clock MUST NOT be presumed safe. Such methods require explicit specification and approval. If required sources conflict beyond an approved rule, the result MUST be CONFLICT/UNKNOWN. A source cannot be declared authoritative merely because it is reachable or has the most recent timestamp.

A single-source provider is not exempt from source authentication, integrity, freshness, uncertainty, and continuity requirements.

### 27.8 Conservative boundary evaluation

Trusted UTC MUST be evaluated against DG-O11 Profile and dataset validity intervals using its uncertainty interval, not only its point estimate.

For a Profile interval `[valid_from_utc, valid_until_utc)`, a time-dependent operation may treat the Profile as definitely in-range only when the complete uncertainty interval is within the valid interval. If uncertainty overlaps either boundary, validity for that operation is UNKNOWN. An explicitly Owner-approved non-expiring Profile policy remains governed by DG-O11.

For dataset coverage `[coverage_start_utc, coverage_end_utc)`, the complete uncertainty interval MUST lie within coverage for a decision requiring certain coverage. At or after coverage_end, the dataset is out of coverage. No final-offset extrapolation is allowed.

The same conservative principle applies to session, rollover, weekly interruption, and other UTC schedule boundaries. If the uncertainty interval crosses a boundary and the decision cannot be proven safe under the applicable approved policy, dependent new exposure and pending fills MUST remain blocked. This does not rewrite G-02, G-06, G-21 or their approved semantics.

### 27.9 Typed provider status and dimension separation

The provider MUST expose dimension-specific statuses and MUST NOT collapse all failures into a generic boolean. At minimum, status families MUST distinguish UTC_VALID, UTC_UNKNOWN, UTC_STALE, UTC_UNCERTAIN, UTC_CONFLICT, UTC_DISCONTINUOUS, UTC_UNAUTHENTICATED, UTC_PROVIDER_UNAVAILABLE, and UTC_INTERNAL_ERROR.

Exact enum values and final symbol names remain implementation details, but MUST be versioned and exhaustively tested. Provider validity MUST remain separate from dataset integrity/authenticity, dataset identity/schema, dataset coverage, Broker Profile validity, operational/revocation state, and schedule validity. A valid UTC snapshot MUST NOT imply that any of those other dimensions is valid. A valid dataset handle under DG-O13 MUST NOT imply Trusted UTC validity.

### 27.10 Offline behavior and last-known-good snapshot

Offline use of a last-known-good UTC snapshot is permitted only while all DG-O11 and DG-O14 conditions remain demonstrably VALID: exact provider and trust-policy identities remain approved; snapshot was previously authenticated and validated; monotonic continuity permits reliable age calculation; sample age remains within the approved offline limit; uncertainty remains within the approved bound; and no unresolved discontinuity, conflict, or revocation invalidates trust.

If monotonic continuity is lost, freshness becomes UNKNOWN; the snapshot MUST NOT be assumed fresh. Host clock or broker server time MUST NOT be used as automatic fallback.

A newer connection, process restart, terminal restart, or provider reappearance does not by itself restore validity. Recovery requires a newly acquired and fully validated snapshot plus revalidation of the relevant Profile, dataset, trust and operational dimensions.

### 27.11 Logical provider interface

The logical interface is:

- `TrustedUtcInitialize(provider_context, out_status)`
- `TrustedUtcAcquireSnapshot(provider_context, out_snapshot, out_status)`
- `TrustedUtcValidateSnapshot(provider_context, snapshot, out_status)`
- `TrustedUtcGetCurrentStatus(provider_context, out_status)`
- `TrustedUtcReleaseSnapshot(snapshot)`

All contexts and trust-policy identities MUST be explicit. Snapshots MUST be immutable and bound to provider/source/trust-policy identity. Numeric UTC outputs MUST be consumed only when status is explicitly VALID. Failure MUST NOT produce a plausible default UTC value.

Final MQL5 declarations, memory ownership, monotonic-clock API binding, provider implementation, and runtime support remain subject to a separate reviewed implementation design.

### 27.12 Diagnostics and auditability

Diagnostics MUST distinguish provider, source, trust-policy, freshness, uncertainty, monotonic continuity, conflict, and boundary failures. Where safe and available, they SHOULD include provider/source identity, sample sequence, UTC estimate, precision, uncertainty, sample age, monotonic identity/status, validation stage, and typed result.

Diagnostics MUST NOT expose credentials, authentication tokens, private keys, or unrelated personal/account information. Logs MUST NOT imply that a dataset, Profile, schedule, or exposure decision is valid merely because UTC acquisition succeeded.

### 27.13 Fail-closed trading behavior

If Trusted UTC is INVALID, UNKNOWN, STALE, UNCERTAIN, CONFLICT, DISCONTINUOUS, unauthenticated, or unavailable, timezone-dependent new exposure decisions MUST be blocked and affected pending fills MUST remain blocked under DG-O11/G-21.

The EA MUST NOT infer UTC from broker or host time, or guess sessions, rollover, weekly close, Profile validity, or dataset coverage. Provider failure MUST NOT trigger unsafe close, modify, reverse, or aggregate operations on existing positions. Existing-position handling remains governed by F-01, F-02, G-21 and ownership-safe protection requirements.

A VALID Trusted UTC snapshot is necessary evidence only; it is not an order authorization. All other applicable gates remain mandatory.

### 27.14 Acceptance evidence required for DG-O14

Before DG-O14 can be marked implementation-accepted, provide at minimum:

1. Frozen provider interface and versioned provider-context/snapshot schemas.
2. Provider/source identity, trust-model and trust-policy registry specification.
3. Authentication and sample-integrity positive/negative evidence.
4. Exact UTC epoch/time-scale, precision, leap-second and overflow representation contract.
5. Uncertainty representation, calibration/provenance and threshold justification.
6. Freshness/sample-age tests using a validated monotonic reference.
7. Monotonic identity, reset, rollback, overflow and discontinuity tests.
8. UTC rollback/forward-jump, sequence anomaly and progression-consistency tests.
9. Multi-source conflict/loss/selection tests where multiple sources are used.
10. Profile valid_from/valid_until boundary tests using uncertainty intervals.
11. Dataset coverage-start/coverage-end boundary tests using uncertainty intervals.
12. Session, rollover and weekly-interruption boundary tests demonstrating conservative behavior without changing approved G-02/G-06/G-21 policy.
13. Offline last-known-good, stale snapshot and lost-monotonic-continuity tests.
14. Recovery/revalidation tests proving restart or reconnection alone does not restore validity.
15. Deterministic Strategy Tester tests with explicitly pinned provider fixtures and trust-policy identities.
16. Fail-closed tests for new exposure and affected pending fills, with no unsafe open-position action or F-01/F-02/G-21 violation.
17. Typed status, diagnostics and sensitive-data leakage tests.
18. Supported MT5 terminal/platform build evidence for every claimed provider capability.
19. Independent security review of source trust, authentication, provider implementation and attack surface.
20. Scope/diff audit proving no unauthorized change to DG-O01–DG-O13, G-01…G-30, strategy, parameters, parameter hash, CSV schema, Broker Profile production values, existing Strategy Tester baselines, or PR #8.

### 27.15 Explicit implementation boundary

DG-O14 approval does NOT authorize selection, procurement, deployment, or production approval of a specific time provider or time authority; NTP, PTP, HTTPS/API, network socket, or other transport selection or activation; DLL, executable, shell process, external service, or new runtime dependency; provider source code, MQL5 implementation, or order-execution integration; trust-registry production changes or revocation transport; Broker Profile production values/mappings/schedules; Strategy Tester fixture or baseline mutation; dataset generation, signing, publication, installation, activation, or rollback; or changes to strategy, parameters, parameter hash, CSV schema, EA source, or PR #8.

Any such capability requires a separate technical/security design, explicit Owner authorization, and its applicable acceptance evidence. Numeric freshness, uncertainty, drift and source-conflict thresholds also remain unset until separately specified and supported by evidence.

### 27.16 Formal Owner decision record

- **Decision ID:** DG-O14
- **Decision date:** 2026-12-26
- **Authority:** Project Owner
- **Decision:** **APPROVED — entire recommendation**
- **Owner note:** Tidak ada.

The Project Owner approves the complete DG-O14 Trusted UTC Provider Contract recommendation in Sections 27.1–27.15 without modification. This approval establishes policy and interface requirements only. It does not approve a production provider, source, transport, runtime dependency, implementation, Broker Profile, Strategy Tester baseline, or broker deployment.

**Implementation boundary:** No provider selection/deployment, network transport, DLL/executable/shell/new runtime dependency, provider implementation, trading integration, trust-registry production change, Profile change, Strategy Tester baseline change, or broker deployment is authorized by DG-O14. DG-O01 through DG-O13 remain unchanged.


## 28. Owner-approved Trusted UTC Source and Provider Architecture — DG-O15

### 28.1 Purpose and scope

DG-O15 establishes the logical architecture and trust boundaries for supplying Trusted UTC to GoldScalper EA. It connects the DG-O14 Trusted UTC Provider Contract to the DG-O13 timezone loader, DG-O11 Broker Profile and validity model, UTC schedule evaluation, and the final trading gates.

This is an architecture decision only. It does not select a production time authority, provider, transport, service, or runtime dependency. It does not authorize implementation, deployment, or trading integration.

### 28.2 Architecture principles

The design MUST remain layered, replaceable, explicit, and fail-closed:

1. **Trusted UTC Authority** — the externally governed authority or source from which time evidence is obtained. Its identity, trust basis, and operational status must be explicit.
2. **Provider Adapter** — source-specific acquisition and normalization boundary. It exposes evidence to the validation layer and MUST NOT authorize orders or make trading decisions.
3. **Trusted UTC Validation Engine** — applies DG-O14 authentication, integrity, freshness, uncertainty, monotonic-continuity, sequence, conflict, and boundary rules. It MUST NOT silently select a Broker Profile or infer a timezone from broker identity.
4. **Immutable Trusted UTC Snapshot** — validated, immutable evidence carrying provider/source/trust-policy identity, UTC estimate, precision, uncertainty, monotonic reference and identity, sequence, authentication/integrity and health state. Consumers MUST NOT receive a bare unqualified wall-clock value as trusted time.
5. **GoldScalper Time Context** — composes only independently validated inputs: the Trusted UTC snapshot, DG-O13 immutable timezone dataset handle, DG-O11 Broker Profile, and the relevant UTC schedule context. Each validity dimension remains independently observable.
6. **Trading Gate** — consumes the validated time context as necessary evidence alongside all other applicable trading gates. A valid time context is not, by itself, an order authorization.

The dependency direction is:

`Trusted UTC Authority → Provider Adapter → Trusted UTC Validation Engine → Immutable Trusted UTC Snapshot → GoldScalper Time Context → Trading Gate`

The timezone dataset loader and Broker Profile are separate validated inputs to GoldScalper Time Context; neither supplies or certifies current UTC.

### 28.3 Provider architecture candidates

The following are architecture candidates, not production selections:

- **A — Host operating-system disciplined clock:** an adapter consumes UTC and health/synchronization evidence from a supported OS time service. A plain host wall-clock reading is insufficient. Authentication, source identity, precision, uncertainty, freshness, and monotonic continuity must be demonstrable.
- **B — Direct network time provider:** a provider adapter obtains remote time evidence. Authentication, message integrity, replay protection, latency, uncertainty, source conflict, outage, and supported-platform behavior require explicit design and proof.
- **C — Dedicated local Trusted UTC service:** a separately operated service obtains and validates UTC and exposes a local interface to the EA. Deployment, IPC authentication/integrity, service identity, availability, lifecycle, attack surface, and terminal/service version compatibility require explicit design and proof.
- **D — Broker server time:** may be retained as broker-operational evidence for a separately defined purpose, but MUST NOT be treated as the primary Trusted UTC authority or used to infer UTC without an independently approved and validated mapping.

No candidate is approved as a production source by DG-O15. Candidate selection requires a separate evidence-based Owner decision.

### 28.4 Replaceable adapter and explicit source selection

The provider adapter MUST be replaceable without changing the downstream validation, snapshot, Time Context, or Trading Gate contracts. Adapter-specific behavior MUST remain behind a versioned interface and explicit provider identity.

Provider selection MUST be explicit in approved configuration/context. The architecture MUST NOT silently fail over to another provider, vote or average sources, choose the nearest value to the host clock, or infer trust from provider availability. Any multi-source policy requires a separately specified trust/conflict model consistent with DG-O14.

An adapter MUST return source evidence and typed acquisition status. It MUST NOT turn missing, stale, unauthenticated, uncertain, or conflicting evidence into a plausible UTC value.

### 28.5 Monotonic time and continuity

Wall-clock UTC and monotonic elapsed time are distinct inputs. A previously validated snapshot may be advanced conceptually as `UTC(t) = UTC₀ + Δt_monotonic` only while the snapshot remains within the approved age/uncertainty policy and the monotonic clock identity and continuity are positively validated.

This is bounded continuity from a validated snapshot, not an unlimited fallback clock. A monotonic reset, identity change, discontinuity, overflow, unexplained UTC progression, or loss of continuity makes freshness UNKNOWN or DISCONTINUOUS under DG-O14. Host wall-clock or broker server time MUST NOT silently replace the trusted source.

### 28.6 Trust boundaries and security responsibilities

The architecture MUST define and test the following boundaries:

1. Authority/source → Provider Adapter: source identity, authentication, message integrity, replay/sequence handling, precision, uncertainty and availability.
2. Provider Adapter → Validation Engine: typed status, provenance, normalized representation, immutable acquisition evidence, and rejection of malformed or incomplete samples.
3. Validation Engine → Snapshot: only fully validated evidence may become an immutable VALID snapshot; validation failure MUST NOT produce a usable trusted-time value.
4. Snapshot → GoldScalper Time Context: consumers receive the exact snapshot identity and validity dimensions; no raw-clock bypass is permitted.
5. Time Context → Trading Gate: time validity is necessary evidence only and cannot bypass other trading/risk/ownership gates.
6. Provider conflicts, stale evidence, revocation, service restart, terminal restart, and recovery: each requires explicit status and revalidation behavior; availability alone does not restore trust.
7. Terminal ↔ broker: broker server timestamps remain distinct from Trusted UTC and are interpreted only through a separately validated Broker Profile and timestamp convention.

Credentials, authentication tokens, private keys, and unrelated account data MUST NOT be exposed in logs or diagnostics.

### 28.7 Broker-agnostic operation

The Trusted UTC architecture is common across brokers. Broker-specific server-time interpretation, timezone mapping, DST behavior, timestamp convention, sessions, rollover, and weekly-close schedules remain explicit Broker Profile concerns under the applicable approved policies.

The architecture MUST NOT infer timezone or UTC offset from broker name, server name, geographic location, symbol, current offset, host timezone, or a sample broker. Exness remains a development/test example only and is not a target-broker restriction.

### 28.8 Failure and recovery behavior

DG-O14 typed statuses and DG-O11 validity dimensions remain authoritative. If Trusted UTC or any required Time Context dimension is INVALID or UNKNOWN, dependent new-exposure decisions and affected pending fills MUST remain blocked.

Provider or time-context failure MUST NOT cause unsafe close, modify, reverse, or aggregate operations on existing positions. Existing-position behavior remains governed by F-01, F-02, G-21, and ownership-safe protection requirements.

Recovery requires a newly acquired and fully validated snapshot plus revalidation of the relevant dataset, Profile, trust, operational/revocation, and schedule dimensions. Reconnection, process restart, service restart, or file presence alone is not recovery.

### 28.9 Acceptance evidence required for DG-O15

Before DG-O15 can be marked implementation-accepted, provide at minimum:

1. A versioned architecture diagram and component responsibility matrix matching Section 28.2.
2. Frozen logical interfaces and versioned schemas between Authority, Adapter, Validation Engine, Snapshot, Time Context, and Trading Gate.
3. Explicit provider identity, source identity, adapter identity/version, and trust-policy binding evidence.
4. A candidate assessment for A/B/C with supported-platform proof, security model, operational dependencies, availability assumptions, precision, uncertainty, freshness, and failure behavior.
5. Evidence that no production provider or transport is implicitly selected by defaults, broker labels, host settings, or environment discovery.
6. Positive and negative authentication, integrity, replay, sequence, malformed-sample, and source-provenance tests for the selected future provider.
7. Monotonic identity, reset, continuity, rollback/forward-jump, drift, age, and uncertainty-boundary tests consistent with DG-O14.
8. Explicit multi-source conflict and failover tests, or proof that the approved single-source policy rejects unconfigured source substitution.
9. Tests proving only a fully validated immutable snapshot can enter GoldScalper Time Context and that raw wall-clock bypasses are impossible.
10. Integration tests proving dataset handle validity, Broker Profile validity, Trusted UTC validity, and schedule validity remain separate dimensions.
11. Broker-agnostic tests covering distinct broker/server timestamp conventions and profiles without inferring timezone from broker identity.
12. Fail-closed tests for new exposure and affected pending fills, plus tests proving no unsafe existing-position action and no violation of F-01/F-02/G-21.
13. Restart, outage, reconnection, offline last-known-good, revocation, and full recovery/revalidation tests.
14. Supported MT5 terminal/build/platform compatibility evidence for every claimed provider, adapter, monotonic-clock, and local-interface capability.
15. Independent security review, deterministic Strategy Tester fixtures with explicit provider/trust-policy identities, diagnostics/privacy tests, and a scope/diff audit proving no unauthorized changes to strategy, parameters, parameter hash, CSV schema, Broker Profile production values, existing Strategy Tester baselines, or PR #8.

### 28.10 Explicit implementation boundary

DG-O15 approval does NOT authorize selection, procurement, deployment, or production approval of candidate A, B, or C; selection or activation of NTP, PTP, HTTPS/API, network sockets, IPC, or any other transport; a dedicated local service/sidecar; DLL, executable, shell process, or new runtime dependency; provider/adapter/validation/snapshot/Time Context source code or MQL5 integration; trading/order-execution integration; production trust registry or revocation transport changes; Broker Profile production values/mappings/schedules; Strategy Tester fixture or baseline mutation; timezone dataset generation, signing, publication, installation, activation, or rollback; or changes to strategy, parameters, parameter hash, CSV schema, EA source, or PR #8.

Any such capability requires a separate technical and security design, explicit Owner authorization, and applicable acceptance evidence. DG-O14 numeric freshness, uncertainty, drift, conflict, and offline-age thresholds remain OPEN until separately specified and justified.

### 28.11 Formal Owner decision record

- **Decision ID:** DG-O15
- **Decision date:** 2026-12-26
- **Authority:** Project Owner
- **Decision:** **APPROVED — entire recommendation**
- **Owner note:** Tidak ada.

The Project Owner approves the complete DG-O15 Trusted UTC Source and Provider Architecture recommendation in Sections 28.1–28.10 without modification. The approved direction is the layered architecture with a replaceable Provider Adapter and explicit separation of authority, acquisition, validation, immutable evidence, Time Context, and trading authorization. No production provider or transport is selected.

**Implementation boundary:** DG-O15 establishes architecture/design direction only. It does not authorize provider selection/deployment, transport activation, service or runtime dependency deployment, source-code implementation, trading integration, Profile/Strategy Tester changes, dataset release/activation, or broker deployment. DG-O01 through DG-O14 remain unchanged.


## 29. Owner-approved Trusted UTC Quantitative Validity Thresholds and Measurement Protocol — DG-O16

### 29.1 Purpose and scope

DG-O16 defines how quantitative Trusted UTC validity limits are to be specified, measured, justified, versioned, tested, and enforced. It operationalizes the numeric-threshold work left OPEN by DG-O14 and preserves the layered architecture approved in DG-O15.

This decision approves the measurement and threshold-governance model. It does not assign numeric threshold values without target-provider and target-runtime evidence. An unspecified threshold MUST NOT be silently defaulted or treated as permissive.

### 29.2 Required threshold dimensions

A future versioned Trusted UTC threshold profile MUST explicitly define, where applicable:

1. **Maximum sample age (`MAX_SAMPLE_AGE`)** — maximum elapsed monotonic time since the validated sample acquisition.
2. **Maximum UTC uncertainty (`MAX_UTC_UNCERTAINTY`)** — maximum justified uncertainty bound for the UTC estimate, with explicit units and interpretation.
3. **Maximum source disagreement (`MAX_SOURCE_DISAGREEMENT`)** — maximum permitted difference among configured sources, only if an explicitly approved multi-source policy is used.
4. **Maximum holdover drift (`MAX_HOLDOVER_DRIFT`)** — maximum permitted uncertainty growth while advancing a prior validated snapshot using monotonic elapsed time.
5. **Maximum offline age (`MAX_OFFLINE_AGE`)** — maximum age during which a previously validated snapshot may remain eligible without acquiring a new source sample, subject to every DG-O11/DG-O14 condition.
6. **Monotonic continuity constraints (`MONOTONIC_CONTINUITY_LIMIT`)** — supported monotonic identity/epoch, resolution, progression, reset, wrap/overflow, and continuity conditions. This is not a substitute for the age or drift limits.

Each threshold MUST have an explicit value, unit, comparison semantics, applicable provider/adapter/platform scope, policy revision, evidence provenance, and effective status. A missing, unsupported, or unvalidated threshold yields UNKNOWN for any dependent validity decision.

### 29.3 Measurement protocol

All age and elapsed-duration measurements MUST use a validated monotonic time source with an explicit identity/epoch and documented resolution. Host wall-clock and broker server time MUST NOT be used to measure sample age or to repair monotonic discontinuity.

For a sample acquired at monotonic instant (M_a) and evaluated at (M_n):

`sample_age = M_n - M_a`

The calculation is valid only if both readings belong to the same validated monotonic identity/epoch and progression is non-negative, representable, and within the supported continuity contract. Reset, identity change, rollback, unexplained discontinuity, or overflow makes freshness UNKNOWN or DISCONTINUOUS.

Measurements MUST record the runtime/build/platform, provider and adapter identity/version, monotonic source identity and resolution, sample sequence, observation interval, test conditions, and measurement uncertainty. Reported precision MUST NOT exceed the evidence actually obtained.

### 29.4 Uncertainty budget

The conceptual UTC uncertainty interval remains:

`[utc_estimate - U_total, utc_estimate + U_total]`

The threshold profile MUST define a conservative uncertainty budget that accounts for every relevant and evidenced component, including source-reported uncertainty, timestamp resolution/quantization, calibration or synchronization evidence, acquisition/transport effects, and holdover growth.

For worst-case bounded components, the default composition rule MUST be conservative addition:

`U_total = U_source + U_resolution + U_calibration + U_acquisition + U_holdover`

A component may be omitted only when the selected provider's evidence proves it is inapplicable or already included in another non-duplicated component. Correlated or statistically characterized components MUST NOT be combined by root-sum-square or averaging unless a separately reviewed statistical model justifies the assumptions, confidence level, correlation treatment, and tail-risk implications. Unknown uncertainty MUST NOT be represented as zero.

The final `U_total` MUST be compared against the approved `MAX_UTC_UNCERTAINTY`. Equality and rounding behavior MUST be explicit and tested; implementation MUST NOT truncate precision to force a pass.

### 29.5 Holdover drift and offline eligibility

Advancing a previously validated snapshot using monotonic elapsed time is bounded holdover, not an independent UTC source and not an unlimited fallback.

Where the provider/clock evidence supports a justified maximum drift rate (D_{max}), the holdover component MAY be bounded as:

`U_holdover <= D_max × elapsed_monotonic_time`

The drift rate, units, calibration, environmental assumptions, uncertainty, and applicable platform/provider scope MUST be evidenced. If drift cannot be bounded, holdover cannot be considered VALID beyond the evidence-supported instant.

Offline eligibility requires all DG-O11, DG-O14, and DG-O15 conditions to remain VALID, including exact provider/trust-policy identity, prior authentication/integrity, monotonic continuity, uncertainty budget, offline-age bound, and no unresolved conflict, discontinuity, or revocation. `MAX_OFFLINE_AGE` MUST NOT exceed the evidence-supported holdover validity. A connection returning or a process restarting does not by itself restore eligibility.

### 29.6 Source disagreement

A source-disagreement threshold applies only when the separately approved architecture/configuration uses multiple sources. The policy MUST define which sources are required, their trust hierarchy, timestamp normalization, comparison window, uncertainty treatment, and the consequence of missing or contradictory samples.

The comparison MUST account for the uncertainty of both sources; a raw point-estimate difference alone MUST NOT conceal overlapping or incompatible uncertainty intervals. The selected rule MUST be deterministic and versioned.

No majority vote, averaging, nearest-host-clock selection, automatic source substitution, or implicit failover is authorized by DG-O16. If the required source set or disagreement policy is missing, or a conflict exceeds the approved rule, the result is CONFLICT/UNKNOWN. A single-source configuration remains subject to source authentication, integrity, freshness, uncertainty, and continuity validation.

### 29.7 Status classification and boundary semantics

The implementation MUST preserve DG-O11/DG-O14 dimension-specific statuses. At minimum:

- `UTC_VALID`: every required measurement and threshold is present, supported, and within its approved limit.
- `UTC_STALE`: sample age exceeds `MAX_SAMPLE_AGE`, or the applicable offline-age limit.
- `UTC_UNCERTAIN`: the justified total uncertainty exceeds `MAX_UTC_UNCERTAINTY`, or cannot be bounded.
- `UTC_CONFLICT`: required source disagreement violates the explicitly approved policy.
- `UTC_DISCONTINUOUS`: monotonic identity/epoch or progression fails its validated continuity contract.
- `UTC_UNKNOWN`: required threshold, evidence, unit, provenance, or supported measurement is missing or not validated.
- Existing DG-O14 states for unauthenticated, unavailable, and internal errors remain distinct and MUST NOT be collapsed into VALID.

All comparisons MUST define inclusive/exclusive semantics and exact-boundary behavior. Tests MUST cover just below, exactly at, and just above each threshold, including representational precision and rounding. No implementation may round, clamp, saturate, or truncate an out-of-bound measurement into an in-bound value.

For Profile validity, dataset coverage, session, rollover, and weekly interruption, the full uncertainty interval MUST be used as already required by DG-O11/DG-O14. If the interval crosses a decision boundary and safety cannot be proven, dependent new exposure and affected pending fills remain blocked.

### 29.8 Evidence-based threshold selection and versioning

DG-O16 deliberately does not prescribe numeric values. Numeric values MUST be proposed only after:

1. The candidate provider/adapter and its supported platform behavior are known and independently evidenced.
2. Target MT5 terminal/build and operating environment are defined.
3. Source precision, timestamp resolution, uncertainty, acquisition latency, calibration and trust evidence are measured.
4. Monotonic source resolution, identity, reset/wrap behavior, drift and continuity are measured on each supported target platform.
5. Normal, degraded, offline, conflict, restart, recovery and boundary conditions are tested.
6. Risk analysis considers effects on dataset coverage, Profile validity, session/rollover, weekly interruption, and the approved fail-closed policy.

Thresholds MUST be versioned in an explicit policy/profile identity. Any change to values, units, comparison semantics, source set, drift model, supported platform, or measurement method requires a new revision, reason, evidence package, impact analysis, regression tests, and explicit Owner approval before it can govern runtime behavior. There MUST be no permissive fallback when a revision is missing or unsupported.

### 29.9 Acceptance evidence required for DG-O16

Before DG-O16 can be marked implementation-accepted, provide at minimum:

1. Versioned threshold-profile schema with every required dimension, unit, comparison rule, scope, provenance, and revision identity.
2. Provider-specific source precision, resolution, timestamp, authentication, uncertainty, calibration and acquisition evidence.
3. Monotonic-clock/platform measurement report covering identity, resolution, progression, reset, rollback, wrap/overflow and discontinuity.
4. Sample-age tests using monotonic elapsed time, including negative, reset, identity-change and overflow cases.
5. Uncertainty-budget derivation with component provenance, non-duplication analysis, conservative composition, and unknown-component behavior.
6. Holdover drift measurements and justified upper-bound model, or evidence that holdover is prohibited for the selected provider/platform.
7. Offline-age and last-known-good tests at just below, exactly at, and just above the approved limit, including revocation and lost-monotonic-continuity cases.
8. Source-disagreement tests for the approved source configuration, or proof that an unconfigured secondary source cannot be silently substituted.
9. Boundary tests for every threshold at below/equal/above values with exact units, precision and rounding behavior.
10. Profile, dataset coverage, session, rollover, and weekly-interruption uncertainty-interval tests consistent with DG-O11/DG-O14 and without changing G-02/G-06/G-21.
11. UTC status classification tests proving missing thresholds/evidence cannot produce UTC_VALID.
12. Restart, outage, reconnection, source change, trust-policy change and recovery/revalidation tests.
13. Deterministic Strategy Tester fixtures pinning provider, adapter, platform assumptions, threshold-profile revision, and trust-policy identity.
14. Supported MT5 build/platform evidence, independent technical/security review, diagnostics/privacy tests, and scope/diff audit proving no unauthorized change to strategy, parameters, parameter hash, CSV schema, Broker Profile production values, existing Strategy Tester baselines, or PR #8.

### 29.10 Explicit implementation boundary

DG-O16 approval does NOT assign numeric values to any threshold; select or approve a production provider, time authority, source set, adapter, or transport; activate NTP, PTP, HTTPS/API, network sockets, IPC, or any other transport; deploy a local service/sidecar, DLL, executable, shell process, or new runtime dependency; implement threshold evaluation, monotonic-clock adapters, provider code, MQL5 interfaces, or trading integration; modify production trust/revocation configuration; change Broker Profile production values/mappings/schedules; mutate Strategy Tester fixtures/baselines; generate, sign, publish, install, activate, or roll back timezone datasets; or change strategy, parameters, parameter hash, CSV schema, EA source, or PR #8.

Any such implementation, provider/platform selection, or numeric threshold proposal requires its own evidence-backed design and explicit Owner authorization. The approvals DG-O01 through DG-O15 remain unchanged.

### 29.11 Formal Owner decision record

- **Decision ID:** DG-O16
- **Decision date:** 2026-12-26
- **Authority:** Project Owner
- **Decision:** **APPROVED — entire recommendation**
- **Owner note:** Tidak ada.

The Project Owner approves the complete DG-O16 Trusted UTC Quantitative Validity Thresholds and Measurement Protocol recommendation in Sections 29.1–29.10 without modification. This approval establishes the measurement, evidence, threshold-governance, status-classification, and fail-closed model only. It deliberately assigns no speculative numeric values.

**Implementation boundary:** DG-O16 does not authorize numeric threshold activation, production provider/transport selection, provider or monotonic-clock implementation, new runtime dependencies, MQL5/trading integration, Profile or Strategy Tester changes, dataset release/activation, or broker deployment. DG-O01 through DG-O15 remain unchanged.


## 30. Owner-approved Monotonic Clock Source, Identity and Continuity Contract — DG-O17

### 30.1 Purpose and scope

DG-O17 defines the monotonic-clock contract required by DG-O16 for measuring sample age, offline age, holdover elapsed time, and continuity. It separates elapsed-time measurement from wall-clock UTC and broker server time.

The contract is intentionally detailed enough to make source identity, lifecycle, failure, and evidence requirements testable. It does not require a complex implementation: the eventual implementation SHOULD use the simplest platform-supported source and adapter that demonstrably satisfies this contract.

### 30.2 Provider-agnostic source architecture

The monotonic clock MUST be accessed through a replaceable, provider-agnostic adapter. Candidate sources remain:

- OS monotonic clock, subject to target-platform availability and lifecycle evidence.
- MT5 runtime counter, subject to documented scope, resolution, lifecycle, and terminal/build behavior.
- Dedicated local clock service, only if separately justified by deployment, IPC, authentication, availability, and security evidence.

These are candidates for evaluation, not approved production choices. No source is selected by DG-O17. A dedicated service MUST NOT be introduced merely to satisfy the abstraction if a simpler source passes the acceptance criteria.

### 30.3 Required reading and identity contract

A monotonic reading MUST expose, directly or through an immutable associated identity record:

- provider/adapter identifier and revision;
- underlying clock-source identity;
- clock epoch or lifecycle identity;
- monotonic counter value;
- counter unit and documented resolution;
- acquisition sequence or equivalent ordering evidence;
- health/continuity status;
- reset, wrap, overflow, or discontinuity information where available.

The representation MUST be sufficient to determine whether two readings are comparable and whether elapsed time can be calculated without ambiguity. Counter values from different identities or epochs MUST NOT be subtracted.

### 30.4 Lifecycle and epoch semantics

The implementation design MUST distinguish, where applicable:

- EA instance restart;
- MT5 terminal restart;
- operating-system restart;
- local clock-service restart;
- provider or adapter replacement/reconfiguration;
- multiple EA instances sharing or independently consuming a clock source.

Identity persistence MUST NOT be assumed across any lifecycle boundary. A restart is not proof of continuity. If the implementation cannot prove that a new reading belongs to the same valid monotonic epoch as the prior snapshot, the prior snapshot's age and holdover continuity become UNKNOWN/DISCONTINUOUS; they MUST NOT be reset to zero or reconstructed from wall-clock time.

The selected source's actual continuity scope MUST be documented and tested on each supported target platform.

### 30.5 Continuity and discontinuity handling

The adapter/validation layer MUST detect or conservatively reject, as applicable:

- counter rollback or negative elapsed time;
- unexplained counter stall where progression is required;
- source identity or epoch change;
- wraparound or overflow that cannot be unambiguously handled;
- acquisition sequence inconsistency;
- resolution too coarse for the required measurement;
- progression outside any subsequently approved, evidence-based continuity tolerance;
- source unavailability or invalid health state.

A discontinuity MUST invalidate dependent freshness/holdover calculations until a new trusted sample and valid monotonic baseline are established under the approved recovery policy. The system MUST fail closed for dependent new-exposure authorization and affected pending fills. Existing-position handling remains governed by F-01/F-02/G-21.

### 30.6 Prohibited time substitution

Host wall-clock, local civil time, and broker server time MUST NOT be used as substitutes for monotonic elapsed-time measurement. They MUST NOT repair rollback, reset, identity change, overflow, or lost continuity. No implicit switch to another clock source is permitted. Any future source change or failover policy requires explicit source selection, evidence, versioned design, and Owner approval.

### 30.7 Logical adapter operations

The implementation MAY use different function names or a smaller API, but it MUST provide equivalent capabilities for:

- initialization and capability discovery;
- acquisition of a monotonic reading plus status;
- retrieval of source/epoch identity and resolution;
- validation of continuity between two readings and safe elapsed-time calculation;
- release/cleanup where the platform requires it.

Illustrative names only: `MonotonicClockInitialize`, `MonotonicClockAcquire`, `MonotonicClockValidateContinuity`, `MonotonicClockGetIdentity`, and `MonotonicClockRelease`. These names and data structures are not mandated.

### 30.8 Integration with DG-O16

DG-O16 sample age, offline age, and holdover calculations MUST consume only readings accepted by the DG-O17 continuity contract. A valid UTC snapshot does not make a discontinuous monotonic clock valid. UTC validity and monotonic-clock continuity remain separately observable dimensions.

DG-O17 does not assign numeric age, resolution, drift, or continuity thresholds. Any required quantitative tolerances MUST be selected under DG-O16 using target-platform measurements, risk analysis, boundary tests, versioned policy, and explicit Owner approval.

### 30.9 Acceptance evidence

Before implementation acceptance, provide:

1. Candidate-source comparison for the target MT5 terminal/build and supported operating systems.
2. Measured counter resolution, progression behavior, and measurement uncertainty.
3. Source identity and epoch behavior across EA, terminal, OS, and service restarts as applicable.
4. Rollback, stall, wraparound, overflow, sequence inconsistency, and unavailable-source tests.
5. Wall-clock adjustment tests proving monotonic elapsed time is unaffected and no wall-clock fallback occurs.
6. Multi-instance tests proving identity and shared-source semantics are deterministic.
7. Provider/adapter replacement and recovery tests.
8. DG-O16 integration tests for sample age, offline age, and holdover calculations, including boundary cases.
9. Deterministic Strategy Tester fixtures for the selected test adapter and lifecycle assumptions.
10. Diagnostics, privacy, platform support, security, and scope/diff evidence.

### 30.10 Explicit implementation boundary

DG-O17 does NOT select an OS, MT5, or local-service production clock source; approve a dedicated service, DLL, executable, shell process, IPC channel, network transport, or new dependency; authorize MQL5/source implementation, Trusted UTC provider changes, numeric DG-O16 threshold values, Profile/Strategy Tester production changes, dataset release/activation, strategy or parameter changes, CSV schema changes, EA source changes, or PR #8 changes.

Any source selection, deployment, implementation, or quantitative tolerance proposal requires target-platform evidence and separate explicit Owner authorization. DG-O01 through DG-O16 remain unchanged.

### 30.11 Formal Owner decision record

- **Decision ID:** DG-O17
- **Decision date:** 2026-12-26
- **Authority:** Project Owner
- **Decision:** **APPROVED — entire recommendation**
- **Owner note:** “Apakah perlu sedetail ini untuk pengukuran waktu?”

The Project Owner approves the complete DG-O17 Monotonic Clock Source, Identity and Continuity Contract recommendation. The Owner note is addressed by retaining a testable design-level contract while explicitly preferring the simplest implementation that satisfies it. No production clock source or implementation complexity is preselected.

**Implementation boundary:** DG-O17 establishes design and validation requirements only. It does not authorize production source selection, deployment, implementation, new dependencies, MQL5/trading integration, numeric DG-O16 thresholds, Profile/Strategy Tester changes, dataset release/activation, or broker deployment.


## 31. Owner-approved Pinned TZif Compilation and Extraction Pipeline — DG-O18

### 31.1 Purpose and decision

DG-O18 selects the reproducible method for transforming the exact pinned IANA tzdb 2026f source into complete timezone transition tables. The Project Owner approves **Candidate A**: compile the pinned tzdb source with a pinned build-time `zic` compiler, then parse and validate the resulting TZif files using a narrowly scoped Python standard-library parser.

The approved logical pipeline is:

`Pinned IANA tzdb 2026f source → pinned zic compiler → TZif output → Python TZif parser → transition normalization and validation → canonical CSV + Manifest`

This is a build/release-time pipeline. Neither `zic` nor the TZif parser is an EA trading-runtime dependency.

### 31.2 Compiler provenance and pinning

- The `zic` compiler MUST be built from, or otherwise demonstrably derived from, the same exact pinned IANA tzdb 2026f source release selected under DG-O03. An arbitrary host/system `zic` binary MUST NOT be accepted.
- The compiler source revision, version, build toolchain, build configuration, flags, and resulting executable digest MUST be recorded as immutable build provenance.
- Compiler acquisition/build MUST be reproducible and isolated from uncontrolled host timezone data.
- The exact compiler flags, toolchain versions, build commands, and binary digest are evidence/prototype details to be established before implementation; DG-O18 does not invent or pre-approve their values.
- The compiler MUST run only as a controlled build-time tool. It MUST NOT be installed as an EA runtime requirement.

### 31.3 TZif parsing and extraction

The Python generator MUST parse compiler-produced TZif files through a narrowly scoped parser implemented with Python standard-library facilities. It MUST NOT depend on private CPython `zoneinfo` internals or undocumented APIs.

The parser MUST validate, as applicable to the supported TZif version and files:
- magic, version, header fields, count fields, and block boundaries;
- transition timestamps and strict ordering;
- type indices and referenced local-time-type records;
- UTC offsets, daylight/standard indicators, and abbreviation references;
- leap-second records and other fields according to the explicitly selected TZif handling policy;
- the 64-bit data block where applicable;
- the POSIX-style footer and recurring future rules where present;
- truncation, invalid counts, out-of-range indices, malformed values, unsupported versions, and trailing or inconsistent data.

Unsupported or ambiguous TZif constructs MUST fail closed. The parser MUST NOT silently discard information that can affect the required transition semantics.

### 31.4 Coverage, recurring rules, and alias integrity

- Output MUST satisfy the exact DG-O04 half-open coverage interval: `[1970-01-01T00:00:00Z, 2051-01-01T00:00:00Z)`.
- Future recurring rules MUST be expanded through the full coverage end. Extraction MUST NOT stop at the last explicit transition stored in the TZif transition array when a footer rule governs later instants.
- The initial offset at coverage start and every transition strictly inside the interval MUST be derived and validated.
- All required named IANA Zone/Link identifiers and the explicit alias-to-target mapping MUST conform to DG-O04. Aliases MUST NOT be silently collapsed, omitted, or assigned a different target.
- Host operating-system timezone files or host-local timezone configuration MUST NOT be used as an alternate source.

### 31.5 Normalization and canonical artifacts

The TZif parser/extractor MUST normalize validated timezone semantics into the already Owner-approved DG-O05 transition records and DG-O06 manifest serialization. DG-O18 does not alter either format, field order, record semantics, canonicalization, or schema version.

The final output MUST retain DG-O05/DG-O06 canonical ordering, encoding, newline, precision, and serialization rules. Compiler output ordering, filesystem enumeration, host locale, or build-machine paths MUST NOT affect canonical artifact bytes.

### 31.6 Independent validation and test evidence

Before a generator implementation can be accepted, evidence MUST include:
1. Exact source archive identity and digest under DG-O03.
2. Pinned `zic` source/version, toolchain, configuration, build instructions, and executable digest.
3. A reproducible compiler build or equivalent independently verifiable provenance.
4. TZif parser tests for valid and malformed headers, counts, block lengths, indices, timestamps, offsets, and supported versions.
5. Footer/recurring-rule tests proving complete future expansion to the DG-O04 coverage end.
6. Alias/Link tests against the exact DG-O04 inventory and mapping.
7. Golden transition comparisons for representative zones, including non-hour and historical second-level offsets where present.
8. Independent reference comparisons that do not merely reuse the parser's own extraction logic.
9. Coverage-start, transition-boundary, and coverage-end tests.
10. Two clean generation runs proving byte-identical deterministic canonical CSV and deterministic manifest fields for identical pinned inputs.
11. Negative tests proving malformed, truncated, unsupported, incomplete, conflicting, or digest-mismatched inputs fail closed and do not publish a successful candidate.
12. Scope/diff evidence proving no changes to EA source, strategy, parameters, CSV schema, manifest schema, or unrelated project modules.

### 31.7 Failure behavior

Any compiler failure, provenance mismatch, TZif parse error, unsupported construct, incomplete coverage, unresolved alias, reference mismatch, nondeterministic output, or canonical-artifact validation failure MUST produce a non-zero failure result. The pipeline MUST NOT publish or mark a partial or invalid dataset as a successful candidate.

### 31.8 Explicit implementation boundary

DG-O18 approves the build-time method and its validation requirements only. It does NOT authorize:
- implementing the Python generator or TZif parser;
- installing or deploying `zic` into production or any EA runtime;
- selecting exact compiler flags, toolchain versions, build commands, or parser code without the required evidence and implementation planning;
- changing DG-O05 CSV format, DG-O06 manifest serialization, DG-O07 signature policy, DG-O04 inventory/coverage, dataset version/baseline, or Strategy Tester fixtures;
- generating, signing, publishing, installing, activating, or rolling back a dataset release;
- implementing the MQL5 loader, signature verifier, Trusted UTC provider, Broker Profile, or trading integration;
- changing strategy, parameters, risk controls, EA source, PR #8, or unrelated branches/PRs.

Any implementation, compiler/toolchain operationalization, artifact release, runtime integration, or schema/baseline change requires its own scoped plan and the applicable explicit Owner authorization. DG-O01 through DG-O17 remain unchanged.

### 31.9 Formal Owner decision record

- **Decision ID:** DG-O18
- **Decision date:** 2026-12-26
- **Authority:** Project Owner
- **Decision:** **APPROVED — Candidate A; entire recommendation**
- **Owner statement:** “Ya setuju kandidat A, Saya setuju rekomendasi DG-018”
- **Selected method:** pinned IANA tzdb 2026f source compiled by a pinned build-time `zic` compiler, followed by a narrowly scoped Python standard-library TZif parser and validated normalization into the existing canonical CSV and Manifest.
- **Implementation boundary:** policy/method approval only. No generator, compiler deployment, dataset release, runtime integration, EA, or strategy implementation is authorized by this decision.


## 32. Proposed zic Build Provenance and Reproducibility Evidence Plan — DG-O19

**Status:** PROPOSED — Project Owner decision required. This section is a design/evidence plan only.

### 32.1 Purpose and boundary

DG-O19 defines the evidence package required to establish the provenance, integrity, and reproducibility of the pinned build-time `zic` compiler selected in DG-O18. It closes the planning gap between the DG-O18 compiler-pinning requirement and a future implementation-ready build procedure.

DG-O19 preserves the DG-O18 Candidate A pipeline:

`Pinned IANA tzdb 2026f source → pinned zic compiler → TZif → Python standard-library TZif parser → validated canonical CSV + Manifest`

The compiler is a build/release-time tool only. It is not an EA runtime dependency. The compiler's identity and provenance MUST be independently verifiable and MUST NOT be inferred merely from a version string, executable filename, host package-manager listing, or the fact that a build command succeeded.

This plan does not select a compiler distribution, operating system, build host, bootstrap compiler, compiler source repository/revision, toolchain, flags, build command, container image, or binary digest. Those are evidence-backed implementation inputs to be proposed separately. No candidate values are silently pre-approved.

### 32.2 Provenance chain and identity model

The evidence package MUST establish an auditable chain with explicit relationships among:

1. **Upstream tzdb source:** exact IANA tzdb 2026f source archive or approved immutable source snapshot; release identity; acquisition reference; byte length; cryptographic digest; and evidence that the source is the expected upstream release.
2. **zic source:** exact source files/revision used to produce the compiler, with a documented relationship to the pinned tzdb 2026f source. If the compiler source is included in the tzdb source release, identify the exact files and revision. If a separate source repository or snapshot is used, justify and pin it explicitly and demonstrate compatibility with the selected tzdb source. No arbitrary host/system `zic` binary qualifies.
3. **Bootstrap/build tools:** compiler(s), linker, assembler, make/build system, SDK, and other tools that materially affect the result. Record names, versions, source/distribution identity, digests where obtainable, and provenance. Identify any bootstrap stage and its trust assumptions.
4. **Build environment:** operating system/distribution and version, architecture/ABI, relevant environment variables, locale, filesystem/path assumptions, build isolation boundary, and all material environment inputs. Record a container/VM image digest only if such an environment is later selected; DG-O19 does not mandate containers.
5. **Build configuration:** exact build scripts/configuration, compiler options, preprocessor definitions, linker options, target architecture, and command sequence. Preserve the canonical command transcript and configuration bytes/digest.
6. **Compiler output:** produced `zic` executable(s), version/help output, file format/architecture, byte length, cryptographic digest, and any separately produced libraries or runtime files required for build-time execution.
7. **Build record:** immutable linkage from every input identity to the exact output binary digest, with build timestamp as provenance metadata only. Timestamps MUST NOT be allowed to conceal nondeterminism or become an undocumented semantic input.

Every identity MUST be content-addressable where applicable. A name/version is descriptive metadata, not a substitute for a digest. The evidence MUST distinguish source identity, build-tool identity, configuration identity, environment identity, and output identity rather than collapsing them into one version label.

### 32.3 Compiler-source relationship to tzdb 2026f

The build plan MUST prove that the selected `zic` implementation is derived from or demonstrably compatible with the exact pinned IANA tzdb 2026f source selected under DG-O03.

Required evidence:

- source archive identity and digest match the DG-O03 pinned source;
- the `zic` source revision and relevant source-file inventory are identified;
- any source overlay, patch, generated file, or local modification is enumerated and justified;
- source-to-binary build relationship is documented;
- the produced compiler's reported version/release metadata is consistent with the pinned source, while recognizing that version text alone is insufficient proof;
- no host-installed timezone database, host `zic`, host `zoneinfo` data, or machine-local timezone configuration is read as an alternate semantic input.

If the proposed build uses a bootstrap compiler or prebuilt tool, its provenance and role MUST be recorded. The bootstrap tool is a build input, not proof that the resulting compiler was built reproducibly. Any trust assumption that cannot be independently verified MUST be explicitly identified as a limitation and must not be described as independently reproduced.

### 32.4 Build isolation and controlled inputs

The future build procedure MUST run in a controlled, documented environment. It MUST:

- begin from a clean source/work directory and clean output directory;
- use only declared, pinned inputs;
- reject unexpected source modifications and untracked build inputs;
- avoid ambient host timezone data and machine-local timezone configuration;
- define relevant locale, path, environment variables, permissions, and target architecture explicitly;
- prevent unrecorded network retrieval during the controlled build;
- keep generated build products separate from source inputs;
- capture complete build command output and exit status;
- fail closed on missing, changed, or unverifiable required inputs.

Network access policy for provisioning pinned inputs is separate from the offline build itself. Once all required source and tool inputs are provisioned, the build/rebuild procedure SHOULD execute without network access. Any exception MUST be explicitly identified and justified before implementation.

The plan does not require a particular container, VM, operating system, or sandbox product. The eventual design MUST select the simplest isolation mechanism whose evidence demonstrates controlled inputs and repeatability.

### 32.5 Reproducibility levels and claims

Evidence MUST label the level actually demonstrated. The following claims are distinct and MUST NOT be conflated:

- **P0 — Provenance recorded:** inputs, tools, configuration, environment, commands, and output digest are recorded. This is traceability, not reproducibility.
- **P1 — Same-environment repeatability (REQUIRED):** the same pinned inputs and materially identical build environment produce equivalent output in repeated clean builds, using separate clean work/output directories. This is the required DG-O19 baseline; it does not prove environment independence.
- **P2 — Independent rebuild (OPTIONAL FUTURE ENHANCEMENT):** a second build is performed independently from the pinned inputs and documented procedure, preferably by a separate operator or isolated build instance, and output identity is compared. This is not a current acceptance prerequisite.
- **P3 — Reproducible binary (OPTIONAL FUTURE ENHANCEMENT):** independent builds produce byte-identical compiler executable bytes and matching cryptographic digests under the defined reproducibility profile. This is not a current acceptance prerequisite.
- **P4 — Reproducible semantic compiler behavior:** where byte identity is not technically achievable or justified, independent builds produce equivalent documented compiler behavior and identical normalized TZif outputs for the complete approved fixture corpus. This is semantic equivalence only, not binary reproducibility; it is not required by the current DG-O19 approval.

DG-O19's required claim is P1. P2/P3 MAY be pursued later if resources become available and a separately scoped proposal is approved. P1 MUST NOT be described as an independent rebuild or P3 binary reproducibility. A successful single build or matching `zic --version` output alone satisfies none of P1–P4.

### 32.6 Clean rebuild and comparison protocol

The required P1 protocol consists of two clean build executions from the same immutable inputs in the one available, controlled build environment:

- Build A and Build B MUST start from separate clean work/output directories.
- Neither build may consume the other build's generated compiler binary or generated outputs.
- Both builds MUST verify the same source, bootstrap toolchain, toolchain, configuration, and materially identical environment identities before execution.
- Each build MUST retain its own full logs, command transcript, exit status, input inventory, output inventory, and digests.
- The comparison MUST report byte length and cryptographic digest for every compiler output and any material build product; the required output comparison is exact byte identity for outputs declared deterministic.
- If outputs differ, preserve both outputs and logs, identify differing files/sections where possible, and classify the cause; do not overwrite one result or normalize away unexplained differences. A mismatch means P1 has not passed until explained and resolved.
- If repeatability requires controlled timestamp, path, archive ordering, build ID, or debug metadata handling, document and justify the exact mechanism. Do not guess reproducibility flags.
- This same-environment repetition is not an independent rebuild. The report MUST state the shared environment and trust assumptions and MUST NOT claim P2 or P3.

A separate operator, machine, VM, container, or external build service is not required for current DG-O19 acceptance.

The build plan MUST distinguish compiler-binary reproducibility from downstream timezone-data reproducibility. Both are useful, but downstream canonical CSV equality does not by itself prove that the compiler binary was reproducibly built.

### 32.7 Compiler qualification and behavior evidence

Before the pinned compiler can be accepted for the DG-O18 pipeline, qualification evidence MUST show:

1. The compiler executable is the exact binary identified by the provenance record.
2. The compiler executes in the declared build-time environment and reports expected identity information.
3. The exact pinned tzdb 2026f source is accepted as input.
4. TZif outputs are generated only for the explicitly requested inventory and are staged in a clean, isolated output directory.
5. A representative and risk-based fixture set covers ordinary transitions, DST gaps/folds, non-hour offsets, historical second-level offsets where present, aliases/Links, coverage-start boundaries, future recurring rules, and the 2051 coverage boundary required by DG-O04.
6. Output differences against independent reference data are investigated; the compiler's output is not validated solely by feeding it into the same parser that generated the expected values.
7. Repeated compiler executions with identical source inputs and options produce equivalent TZif outputs.
8. Compiler diagnostics and exit codes are retained; warnings are classified and not silently ignored.
9. No system timezone database, host `zic`, or ambient local timezone setting affects results.
10. Unsupported or malformed input causes a non-zero failure and cannot leave a candidate marked successful.

These tests qualify the compiler stage only. They do not replace DG-O18's independent TZif parser validation, DG-O05/DG-O06 canonical artifact validation, generator golden/property tests, or later MQL5 cross-implementation tests.

### 32.8 Required provenance evidence bundle

The future build evidence bundle MUST be immutable and associated with a unique build-record identifier. It MUST include, at minimum:

| Evidence ID | Evidence item | Minimum content |
|---|---|---|
| DG19-E01 | Upstream source receipt | tzdb 2026f release identity, acquisition source, archive length and digest |
| DG19-E02 | zic source identity | source revision/snapshot, relevant file inventory, patches/overlays and source digest |
| DG19-E03 | Bootstrap provenance | bootstrap compiler/tool identity, version, distribution/source and digest where available; trust assumptions |
| DG19-E04 | Toolchain inventory | compiler, linker, assembler, build system, SDK and material tool versions/identities |
| DG19-E05 | Environment manifest | OS, architecture, ABI, locale, relevant environment, isolation boundary and image digest if used |
| DG19-E06 | Build configuration | exact flags/options, scripts, build commands, configuration bytes and digest |
| DG19-E07 | Build execution log | ordered command transcript, start/end metadata, exit codes, warnings and errors |
| DG19-E08 | Compiler output identity | executable name, file type/architecture, length, cryptographic digest and version/help output |
| DG19-E09 | Same-environment repeatability comparison | Build A/B identities, separate clean workspace/output evidence, per-output digest comparison and variance report; explicitly state shared environment and that this is P1, not P2/P3 |
| DG19-E10 | Functional qualification | representative TZif outputs, fixture results, independent comparisons and boundary evidence |
| DG19-E11 | Input closure and offline evidence | declared input inventory, network-disabled or equivalent offline execution evidence, undeclared-input checks |
| DG19-E12 | Scope and integrity audit | exact source commit, changed-file list, scope report, evidence hashes, and proof no prohibited project areas changed |

The evidence bundle MUST be retained in a location and format selected under the repository's document/evidence governance. Existing `docs/audit/**` records remain append-only; DG-O19 does not authorize overwriting any prior audit/evidence file or selecting a new evidence storage policy.

### 32.9 Integrity, custody, and independent verification

The provenance record MUST bind the exact input digests, build configuration digest, environment identity, build procedure revision, output executable digest, and evidence-bundle digest.

At least one verification path MUST recompute recorded digests from the retained bytes rather than trusting copied digest strings. A reviewer must be able to retrieve the declared source/tool/configuration evidence and confirm that the recorded hashes match.

Evidence must identify who or what performed each build, whether the build was owner-supplied or independently reproduced, and which inputs or infrastructure were shared. The terms "independent", "reproducible", and "verified" MUST be used only for the level demonstrated. ChatGPT analysis of logs or hashes is not a substitute for an actual second build.

No signing key, trust service, signature algorithm, remote attestation provider, artifact registry, or new transport is selected by this plan. Any such mechanism requires a separate security design and explicit Owner approval where it creates a new trust or runtime dependency.

### 32.10 Acceptance gates for the zic provenance plan

A future zic build implementation/evidence package MUST be evaluated against the following gates:

| Gate | Acceptance condition | Required disposition |
|---|---|---|
| DG19-G01 Source binding | tzdb 2026f and zic source identities are pinned and their relationship is demonstrated | PASS/FAIL/NOT VERIFIED |
| DG19-G02 Toolchain closure | every material build tool and bootstrap dependency is identified and pinned or its residual trust is explicitly accepted | PASS/FAIL/NOT VERIFIED |
| DG19-G03 Controlled environment | material environment inputs are controlled, inventoried, and isolated from host timezone data | PASS/FAIL/NOT VERIFIED |
| DG19-G04 Build record | exact configuration, commands, logs, exit codes, warnings, and outputs are retained | PASS/FAIL/NOT VERIFIED |
| DG19-G05 Binary identity | executable type, architecture, length, and cryptographic digest are verified from retained bytes | PASS/FAIL/NOT VERIFIED |
| DG19-G06 P1 repeatability | two clean builds in the available controlled environment use separate work/output directories and have documented output comparison | PASS/FAIL/NOT VERIFIED |
| DG19-G07 Claim accuracy | P1 is accurately labelled same-environment repeatability; no P2/P3 claim is inferred | PASS/FAIL/NOT VERIFIED |
| DG19-G08 Functional qualification | compiler TZif outputs pass representative boundary, alias, recurrence, and independent-reference checks | PASS/FAIL/NOT VERIFIED |
| DG19-G09 Offline input closure | controlled build runs without undeclared network or host timezone inputs | PASS/FAIL/NOT VERIFIED |
| DG19-G10 Scope integrity | exact diff proves no EA source, strategy, parameters, parameter hash, CSV/Manifest schema, runtime loader, Trusted UTC provider, Broker Profile, Strategy Tester baseline, or PR #8 change | PASS/FAIL/NOT VERIFIED |
| DG19-G11 Evidence review | provenance chain and evidence hashes are recomputed/reviewed from retained bytes by a separate review activity; review is not represented as an independent rebuild | PASS/FAIL/NOT VERIFIED |

A planning document or approved design cannot be marked as a completed compiler build, reproducibility test, or implementation acceptance. All gates remain NOT VERIFIED until supported by retained execution evidence.

### 32.11 Failure and exception handling

The build/evidence process MUST fail closed or remain NOT VERIFIED when:

- source identity or digest does not match the pinned source;
- compiler source-to-tzdb relationship cannot be established;
- a material bootstrap/toolchain input is unknown or unrecorded;
- the build consumes host timezone data or an arbitrary system `zic`;
- a build command, configuration, or environment input is missing from the record;
- required outputs are missing, malformed, or have unverifiable digests;
- independent rebuilds differ without a fully explained and accepted cause;
- offline execution depends on undeclared network retrieval;
- compiler output cannot be independently qualified against expected fixtures;
- evidence is incomplete, altered, or not traceable to the exact build inputs and outputs.

Any exception, such as inability to achieve byte-identical P3 output, MUST include the technical cause, exact observed variance, impact on trust, compensating evidence, and the weaker claim being proposed. It requires explicit Owner disposition before it can be treated as an accepted alternative. There is no automatic waiver from a successful downstream CSV build.

### 32.12 Explicit implementation and authorization boundary

DG-O19, even if approved, establishes a provenance and reproducibility evidence plan only. It does NOT:

- select the `zic` source distribution/revision, bootstrap compiler, compiler/toolchain versions, OS, architecture, build host, container/VM, build flags, or exact build commands;
- authorize downloading, compiling, building, installing, or distributing a `zic` executable;
- authorize implementing generator code, TZif parser code, build scripts, CI workflows, or release automation;
- authorize generating, signing, publishing, installing, activating, or rolling back timezone datasets;
- select a signing service, artifact registry, remote attestation mechanism, network transport, credential, or new dependency;
- authorize any runtime installation or dependency on `zic`, Python, a shell, executable, DLL, external service, or network transport;
- authorize MQL5 loader, Trusted UTC provider, Broker Profile, trading integration, or Strategy Tester implementation/configuration changes;
- change DG-O01 through DG-O18, DG-O04 coverage/inventory, DG-O05 CSV format, DG-O06 Manifest serialization, DG-O07 signature policy, strategy, risk controls, parameters, parameter hash, CSV schema, EA source, PR #8, or unrelated project branches/PRs.

A subsequent, separately scoped implementation proposal MUST present concrete candidate inputs, source/toolchain provenance, build isolation, exact commands/options, measured rebuild evidence, and scope controls for explicit Owner authorization. DG-O18's Candidate A remains the selected method; DG-O19 does not select a competing pipeline.

### 32.13 Open implementation questions

The following remain OPEN until supported by evidence and a separate implementation proposal:

1. Which exact zic source revision/distribution is the best-supported match for the pinned tzdb 2026f input?
2. Which bootstrap compiler and build toolchain can be independently identified and trusted?
3. Which target build environment and isolation mechanism provide sufficient input closure with minimal complexity?
4. Is byte-identical P3 binary reproducibility achievable for the selected toolchain, or is a documented P4 semantic-equivalence claim technically necessary?
5. Which cryptographic digest algorithm and evidence bundle format align with the existing repository integrity policy without changing DG-O06 Manifest or DG-O07 signature policy?
6. Where should immutable compiler provenance evidence be retained under existing repository evidence governance?
7. Whether a future separately scoped P2/P3 enhancement is justified when additional build resources become available; no independent build environment is required for current acceptance.

No numeric or toolchain values are supplied as defaults by this section.

### 32.14 Proposed Owner decision record

- **Decision ID:** DG-O19
- **Decision:** OWNER-APPROVED (2026-12-26).
- **Approved proposal:** Sections 32.1–32.13 as the zic Build Provenance and Reproducibility Evidence Plan, revised to require P1 same-environment repeatability only.
- **Owner note:** No separate Owner note; approval is based on the revision that does not require a separate build environment.
- **Required target:** P1, using two clean builds in separate work/output directories within the same controlled environment. Audit Chat may review/recompute retained evidence but this is not an independent rebuild.
- **Optional future enhancements:** P2 independent rebuild and P3 byte-identical binary reproducibility; neither is a current acceptance blocker.
- **Implementation boundary:** plan/evidence requirements only; no compiler acquisition/build/installation, generator/parser/build-script/CI implementation, dataset release, runtime integration, EA/strategy changes, or PR #8 changes.

## 33. Proposed zic Source Identity and Version Pinning Policy — DG-O20

**Status:** PROPOSED — Project Owner decision required. This section defines a source-identity policy proposal only.

### 33.1 Purpose and relationship to prior decisions

DG-O20 resolves the source-identity question left OPEN by DG-O18 and DG-O19: which authoritative upstream source distribution should supply the zic compiler source used in the approved Candidate A pipeline.

DG-O20 does not replace the approved timezone-data baseline:
- DG-O03 remains pinned to the official complete IANA tzdb 2026f distribution archive, tzdb-2026f.tar.lz.
- DG-O18 remains Candidate A: pinned IANA tzdb source → pinned build-time zic → TZif → Python standard-library parser → canonical CSV + Manifest.
- DG-O19 remains the provenance and evidence plan, with P1 same-environment repeatability required; P2/P3 optional.

### 33.2 Proposed source identity

**Proposed Candidate A:** use the official IANA release archive tzcode2026f.tar.gz as the source distribution from which the build-time zic executable is built, and use the already approved tzdb-2026f.tar.lz archive as the complete pinned tzdb source/data input under DG-O03.

The two archives are proposed as paired artifacts from the same IANA release identifier, 2026f; they are not interchangeable:
- tzcode2026f.tar.gz: compiler/code source distribution, including the source from which zic is built.
- tzdb-2026f.tar.lz: complete tzdb distribution already approved under DG-O03 and retained as the source/data baseline.

This proposal is based on the IANA tz-announce 2026f release notice, which publishes both archive names, identifies release 2026f with upstream repository commit a6cb1a1cebcc96269a02b25323c1a9424e3349a8, and publishes a SHA-512 checksum and detached GPG signature for tzcode2026f.tar.gz. The release notice also cautions about older zic versions 2023d through 2026a when compiling newer timezone data in default slim mode. The notice is evidence for candidate identity and release relationship, not proof that any archive has been acquired or locally verified.

Reference:
- IANA tz-announce 2026f release notice: https://lists.iana.org/hyperkitty/list/tz-announce%40iana.org/latest?page=1
- Official IANA code archive: https://www.iana.org/time-zones/repository/releases/tzcode2026f.tar.gz
- Official IANA detached signature: https://www.iana.org/time-zones/repository/releases/tzcode2026f.tar.gz.asc
- Upstream source repository/tag: https://github.com/eggert/tz/tree/2026f

### 33.3 Required identity and verification evidence

If Candidate A is approved, a future separately authorized acquisition/build plan MUST:
1. Acquire only the versioned official IANA archive URL; MUST NOT use a moving latest alias.
2. Verify the detached upstream signature using an explicitly validated IANA release-signing key and documented trust procedure. Key identity and trust validation evidence MUST be retained; this section does not pre-approve a keyring or key-management mechanism.
3. Verify the published SHA-512 checksum from the release notice and independently compute SHA-256 and byte length from the acquired archive for the project source lock.
4. Record the archive filename, release identifier, acquisition URL, signature result, signing-key fingerprint, published SHA-512, locally computed SHA-256, byte length, and acquisition timestamp.
5. Inspect the archive inventory and identify the exact zic source files and any build inputs; do not infer file membership from the archive name.
6. Demonstrate that the tzcode2026f and tzdb-2026f artifacts correspond to the same official 2026f release lineage. Record the upstream release notice and commit/tag relationship.
7. Preserve both source archives as immutable, separately identified inputs. Do not silently substitute files from a host installation, operating-system package, another tzcode release, or an unpinned repository checkout.
8. Keep the compiler source archive identity separate from the timezone data archive identity in all provenance records and evidence manifests.

A successful checksum comparison alone does not establish upstream authenticity; signature verification and trust-key validation remain distinct evidence.

### 33.4 Compatibility and compiler qualification

The 2026f release identity is the proposed source baseline, not a blanket assertion that every compiler option or TZif output is correct for this project.

Before the compiler is accepted:
- build provenance MUST satisfy DG-O19, including P1 repeatability;
- the compiler's source revision and binary digest MUST be bound to the exact acquired tzcode2026f.tar.gz bytes;
- qualification MUST exercise the full DG-O04 zone/alias inventory and coverage interval, including recurring future rules through 2051;
- TZif outputs MUST pass DG-O18 parser, structural, semantic, alias, boundary, and independent-reference tests;
- any release-specific warning or compatibility concern MUST be addressed by measured evidence. Compiler flags MUST NOT be guessed from release notes or selected in this policy decision.

The IANA release notice's warning about older compiler versions is a reason to avoid arbitrary host/system zic binaries; it does not by itself establish the required compiler options or prove Candidate A's end-to-end correctness.

### 33.5 Alternatives and decision framing

- **Candidate A — official version-matched tzcode archive (recommended):** build zic from official IANA tzcode2026f.tar.gz, paired with the DG-O03 tzdb-2026f.tar.lz source/data baseline. This cleanly separates compiler source identity from data-source identity while keeping both pinned to release 2026f.
- **Candidate B — extract compiler source only from the DG-O03 complete tzdb archive:** use the exact zic source files contained in tzdb-2026f.tar.lz, if archive inspection proves that it contains the complete source and build inputs needed. This minimizes the number of source archives but requires evidence of archive contents and build completeness.
- **Reject / defer:** do not select a compiler source distribution until archive contents, upstream authenticity, and release relationship can be verified. No host/system compiler fallback is permitted.

The recommendation is Candidate A because IANA publishes a distinct versioned tzcode source archive and its detached signature/checksum alongside the matching 2026f data and complete tzdb archives. Candidate B remains technically possible but is not selected by this proposal.

### 33.6 Explicit boundary

Even if DG-O20 is approved, it approves only the source-identity policy. It does NOT:
- authorize downloading/acquiring either archive or importing it into the repository;
- establish measured SHA-256 values or byte lengths;
- validate or install signing keys or create a trust/key-management service;
- authorize compiling, building, installing, or distributing zic;
- select a bootstrap compiler, OS, architecture, build toolchain, flags, commands, container/VM, or build host;
- authorize generator/parser/build-script/CI/release automation implementation;
- authorize TZif generation, timezone dataset signing/publication/installation/activation/rollback;
- alter DG-O03's approved data archive, DG-O04 inventory/coverage, DG-O05 CSV, DG-O06 Manifest, DG-O07 signature policy, DG-O18 Candidate A, or DG-O19 P1/P2/P3 evidence policy;
- authorize MQL5 loader, signature verifier, Trusted UTC provider, Broker Profile, Strategy Tester, trading integration, EA source, strategy, parameters, or PR #8 changes.

Any acquisition, trust-key validation, compiler build, toolchain choice, exact build procedure, or implementation requires a separately scoped evidence-backed plan and explicit Owner authorization.

### 33.7 Proposed Owner decision record

- **Decision ID:** DG-O20
- **Decision:** OWNER-APPROVED (2026-12-26).
- **Approved proposal:** Candidate A — official IANA tzcode2026f.tar.gz as the source distribution for building zic, paired with the DG-O03-approved tzdb-2026f.tar.lz source/data archive; adopt Sections 33.1–33.6 as the source identity and pinning policy.
- **Owner statement:** “Setuju seluruh rekomendasi DG-O20 — Candidate A.”
- **Owner note:** “Tidak ada.”
- **Implementation boundary:** policy approval only; no archive acquisition, signature-key deployment, compiler build/installation, toolchain or build-command selection, generator/parser/CI implementation, dataset release, runtime integration, or EA/strategy changes.

## 34. Proposed IANA Release-Signing Key Trust and Source-Archive Signature Verification Policy — DG-O21

**Status:** PROPOSED — Project Owner decision required. This section defines a source-authenticity trust policy only.

### 34.1 Purpose and separation from approved decisions

DG-O21 addresses the trust-bootstrap question explicitly left open by DG-O20: how the project establishes that the OpenPGP public key used to verify IANA release-archive signatures is genuinely an authorized IANA/tzdb release-signing key.

This decision concerns upstream source acquisition authenticity only. It MUST remain separate from:
- DG-O07's Ed25519 trust registry for GoldScalper's own signed timezone dataset releases;
- DG-O14/DG-O15 Trusted UTC provider trust and runtime authority;
- DG-O19 compiler build provenance and P1 repeatability;
- the MQL5 runtime verifier or any EA runtime key store.

An IANA OpenPGP key MUST NOT be inserted into, treated as, or substituted for the DG-O07 Ed25519 runtime trust registry.

### 34.2 Proposed trust-bootstrap policy

**Recommended Candidate A — independently corroborated fingerprint pinning, then explicit local trust.**

Before any source archive signature is accepted, a future authorized acquisition procedure MUST:

1. Obtain the candidate public key from an authoritative IANA/tz project-maintainer publication or another explicitly identified upstream-controlled distribution channel.
2. Obtain the complete primary-key fingerprint and relevant signing-subkey relationship from a second channel that is operationally and administratively independent of the archive/signature download path.
3. Compare the full fingerprint character-for-character. A short key ID, user ID/email, keyserver search result, HTTPS transport alone, or signature packet's issuer key ID is not sufficient identity evidence.
4. Record the exact fingerprint, primary-key and signing-subkey fingerprints/IDs, key algorithm/size, user IDs as descriptive metadata only, source URLs/channels, retrieval timestamps, and the evidence used to establish channel independence.
5. Require explicit Project Owner acceptance of the fingerprint evidence before importing the key into a dedicated, project-controlled verification keyring.
6. Pin the accepted fingerprint in a version-controlled source-acquisition lock/evidence record. The trust decision MUST NOT be inferred automatically from a key downloaded alongside the archive or signature.

The second channel is a corroboration path, not an automatic trust vote. If two channels disagree, cannot be shown independent, or do not publish the full fingerprint, verification status is UNKNOWN and acquisition MUST remain blocked.

No specific fingerprint, key ID, keyserver, keyring product, GnuPG version, key-storage location, or operator procedure is selected by this proposal.

### 34.3 Signature verification requirements

After the trust anchor is explicitly accepted, a separately authorized acquisition procedure MUST:

- use the exact versioned IANA archive URLs selected by DG-O20, never a moving `latest` alias;
- retrieve each archive's detached `.asc` signature from the corresponding versioned IANA release path;
- verify each archive against its detached signature using the accepted pinned public key and an isolated verification keyring containing only the explicitly approved trust material and necessary certification chain;
- establish that the signing key or signing subkey is bound to the pinned primary-key fingerprint and is valid for the signature's creation time under the documented policy;
- reject bad, missing, ambiguous, malformed, or unverifiable signatures; no checksum-only or unsigned fallback is permitted;
- independently compare the archive's SHA-512 digest with the checksum published in the corresponding official release notice, then calculate local SHA-256 and byte length as required by DG-O20;
- retain the exact archive, detached signature, public-key certificate bytes, fingerprint evidence, verifier output, checksum source snapshot, and computed digest record as immutable acquisition evidence.

A valid signature establishes integrity/authenticity relative to the accepted key; it does not prove the archive is correct for the project's use, complete, safe to extract, or compatible with the selected compiler. DG-O19/DG-O20 qualification requirements remain mandatory.

### 34.4 Key lifecycle, compromise, and failure handling

The acquisition policy MUST fail closed when:
- the full fingerprint cannot be independently corroborated;
- the key or signing subkey is revoked, disabled, expired under the accepted policy, or not valid at the signature creation time;
- the signature was made by an unapproved key or an unbound signing subkey;
- signature verification and the published checksum disagree;
- the release notice, archive, detached signature, or key material cannot be tied to the same pinned release identity;
- key status or revocation evidence is unavailable where the policy requires it.

A key rotation, replacement, additional signing key, or emergency trust change requires a new explicit Owner decision and immutable evidence. A newly downloaded key MUST NOT silently replace the pinned key. Historical acquisition records MUST preserve the exact key certificate and trust evidence used at the time; later revocation must be recorded as a trust-status event and must not rewrite historical evidence.

If upstream key status cannot be established reliably, the disposition is NOT VERIFIED; the project MUST defer acquisition/use rather than downgrade to checksum-only acceptance.

### 34.5 Alternatives and decision framing

- **Candidate A — independently corroborated fingerprint pinning (recommended):** establish the complete fingerprint through two independent channels, obtain explicit Owner acceptance, pin it, and verify versioned archive signatures in a dedicated keyring. This avoids treating the archive host or release announcement as its own trust anchor.
- **Candidate B — trust-on-first-use from the IANA release announcement or archive host:** reject. It makes the same delivery channel the source of both the artifact and the trust identity, so it does not independently establish signer identity.
- **Candidate C — generic public keyserver/key-directory lookup without independent fingerprint confirmation:** reject as a sole trust basis. Key discovery may assist retrieval but does not establish that the retrieved key is the intended upstream signer.

Candidate A is recommended. It is deliberately conservative and does not require a new always-on service, remote attestation provider, runtime dependency, or separate build environment.

### 34.6 Required evidence record

A future, separately authorized verification record MUST include at minimum:
- acquisition record ID and exact DG-O20 release/archive identities;
- versioned archive and detached-signature URLs and exact retained bytes;
- official release-notice snapshot and published SHA-512 value;
- public-key certificate bytes and full primary/signing-subkey fingerprints;
- both fingerprint corroboration sources, timestamps, and independence rationale;
- Owner acceptance reference for the pinned fingerprint;
- verification tool identity/version and exact verification command/options;
- signature verification result, signature creation time, key validity/revocation assessment, and any warnings;
- locally computed SHA-512, SHA-256, byte length, and comparison results;
- immutable evidence digests and exact source-control revision for the acquisition procedure.

No evidence record may claim authenticity solely from a matching checksum or a short key ID.

### 34.7 Explicit boundary

Even if DG-O21 is approved, it approves only the trust-bootstrap and source-signature verification policy. It does NOT:
- select or approve an actual IANA signing-key fingerprint, key ID, public-key certificate, keyserver, keyring, verifier version, or exact command;
- authorize retrieving, importing, trusting, or deploying any signing key;
- authorize downloading/acquiring either DG-O20 archive or its detached signature;
- authorize signature/checksum verification execution or creation of a source lock based on measured bytes;
- authorize compiling/installing zic, selecting bootstrap/compiler toolchains, or running build commands;
- authorize generator, parser, acquisition-script, CI, release automation, dataset generation/publication, or runtime implementation;
- change DG-O03 through DG-O20, DG-O07's Ed25519 policy, any CSV/Manifest schema, MQL5 loader, Trusted UTC provider, Broker Profile, Strategy Tester, EA source, strategy, parameters, risk controls, or PR #8.

Any actual fingerprint acceptance, key import, archive acquisition, verification execution, tool selection, or implementation requires a separately authorized evidence-backed step and explicit Project Owner authorization.

### 34.8 Formal Owner decision record

- **Decision ID:** DG-O21
- **Decision:** OWNER-APPROVED (2026-12-26).
- **Approved proposal:** Candidate A — adopt Sections 34.1–34.7: independently corroborated full-fingerprint pinning through two independent channels; explicit Owner acceptance before trusting the fingerprint; a dedicated isolated verification keyring; mandatory detached OpenPGP signature verification and published SHA-512 checksum verification for the DG-O20 versioned IANA source archives; and fail-closed key lifecycle and verification handling.
- **Owner statement:** “Setuju seluruh rekomendasi DG-O21 — Candidate A.”
- **Owner note:** “Tidak ada.”
- **Implementation boundary:** policy approval only; no fingerprint/key selection, retrieval/import/deployment, archive acquisition, verification execution, compiler/toolchain build, acquisition or CI implementation, dataset release, runtime integration, or EA/strategy changes.

## 35. Proposed Bootstrap Toolchain and Build Environment Policy — DG-O22

**Status:** PROPOSED — Project Owner decision required. This section defines the bootstrap/toolchain and build-environment policy for the future DG-O18 Candidate A compiler build. It does not select exact tool versions or authorize a build.

### 35.1 Purpose and relationship to approved decisions

DG-O22 addresses the remaining DG-O19 questions concerning bootstrap compiler/toolchain trust, build-environment isolation, and material toolchain input closure.

It preserves the approved decisions:
- DG-O18: Candidate A — pinned IANA tzdb source compiled by pinned build-time `zic`, followed by the Python standard-library TZif parser.
- DG-O19: P1 same-environment repeatability is required; P2/P3 remain optional.
- DG-O20: official `tzcode2026f.tar.gz` is the zic source distribution, paired with `tzdb-2026f.tar.lz`.
- DG-O21: source archive signatures require independently corroborated, Owner-accepted IANA signing-key trust and fail-closed verification.

The bootstrap compiler is a build-time tool used to produce the pinned `zic` executable. Neither the bootstrap compiler nor `zic` becomes an EA runtime dependency.

### 35.2 Recommended environment policy — Candidate A

**Candidate A (recommended): a minimal, immutable Linux OCI build image with a distribution-authenticated and version-pinned bootstrap toolchain.**

The future controlled build environment SHOULD:
1. Use a minimal Linux OCI image published by an identified official operating-system distribution.
2. Pin the image by immutable content digest, not by a floating tag such as `latest` or a moving release alias.
3. Provision the bootstrap compiler and required build tools from the same distribution's authenticated package ecosystem, using an immutable repository snapshot or equivalent immutable package source.
4. Pin every material package to an exact version and package digest where available; retain repository metadata, signature-verification evidence, package identities and the complete installed-package inventory.
5. Treat the bootstrap compiler and toolchain as explicit, trusted binary inputs. Their source, publisher, package-signing trust chain, version, architecture and digests MUST be recorded. DG-O22 does not require recursively rebuilding the bootstrap compiler from source.
6. Build `zic` from the exact DG-O20-pinned `tzcode2026f.tar.gz` source bytes, with the DG-O03-pinned `tzdb-2026f.tar.lz` as the paired timezone data/source input.
7. Use a clean, unprivileged build process with declared read-only source inputs and separate writable work/output directories. The build MUST NOT require privileged container mode, host compiler access, host timezone files, or host package-manager state.
8. Provision all pinned inputs before the controlled build. The actual compiler build and P1 repeatability executions SHOULD run with network access disabled.
9. Record the OCI image identity, container engine/runtime identity, host kernel/architecture information and all environment details material to the build. The container boundary MUST NOT be described as a fully independent machine or as proof of host independence.

A container is the selected isolation class under this proposal, not a guarantee of hermeticity by itself. Input closure and host-influence checks remain mandatory under DG-O19.

### 35.3 Bootstrap trust and toolchain closure

The future implementation plan MUST establish a verifiable trust chain for the bootstrap environment:

- **Base image:** identify the official publisher and immutable image digest; retain the publisher's available authenticity/provenance evidence and the method used to establish that the digest belongs to the intended distribution image.
- **Package source:** use a fixed, immutable package-repository snapshot. Validate repository metadata and package signatures using the distribution's documented trust mechanism; record the trust-anchor/keyring identity and verification result.
- **Bootstrap compiler:** record package name, exact version/revision, architecture, package digest, compiler identity output, publisher and trust evidence. A version string alone is not sufficient identity.
- **Build tools:** inventory all material compiler, linker, assembler, make/build-system, SDK, header/library and system package inputs. Any tool that can affect the output is material and must be pinned or explicitly justified as non-material with evidence.
- **Runtime libraries:** record relevant libc/header and ABI inputs used to build the executable; do not assume the host's libraries are equivalent to those in the image.
- **Environment:** explicitly control and record locale, timezone, environment variables, path, umask/permissions, working directory assumptions, filesystem behavior and architecture. Build behavior MUST NOT depend on the host's local timezone or ambient tzdb.
- **Network:** no unrecorded downloads, package resolution, source checkout, remote scripts, or network-based version discovery may occur during the controlled build.

If the base image or package-signing trust chain cannot be established, the bootstrap environment is NOT VERIFIED and the build MUST NOT proceed.

### 35.4 Build isolation and host boundary

The controlled build MUST:
- run as a non-root/unprivileged user where technically feasible;
- use a clean image and separate clean work/output directories for Build A and Build B;
- mount or stage pinned source/tool inputs read-only and keep generated outputs outside the source tree;
- avoid mounting host compiler binaries, host system include/library directories, host timezone databases, user home configuration, credentials, or unrelated writable host paths;
- use no secrets or signing credentials during compiler construction;
- disable network access during build execution after inputs have been provisioned;
- retain the exact image digest and container runtime/host details for both Build A and Build B;
- detect and reject undeclared inputs or unexpected source modifications;
- preserve all failed build outputs and logs for diagnosis rather than silently replacing them.

The container runtime, host kernel, host architecture, and any unavoidable host interfaces are part of the recorded environment. DG-O19 P1 requires two materially identical executions in the same controlled environment; it does not require a second host, operator, VM, or independent build service.

### 35.5 Reproducibility and environment policy

DG-O22 adopts DG-O19's existing reproducibility levels without changing their meaning:
- P0 provenance recording is mandatory.
- P1 same-environment repeatability using separate clean work/output directories is REQUIRED.
- P2 independent rebuild and P3 byte-identical binary reproducibility remain OPTIONAL future enhancements and are not current acceptance blockers.
- A container image digest does not by itself prove that all host inputs are controlled or that a build is hermetic.
- The build report MUST identify any shared host/runtime dependencies and MUST NOT claim P2/P3 or full hermeticity unless separately demonstrated.

Build A and Build B MUST use the same pinned image, bootstrap packages, source archives, build configuration and materially identical environment. Neither execution may consume the other's compiler binary or outputs. Output comparison and mismatch handling remain exactly as required by DG-O19 Section 32.6.

### 35.6 Alternatives and decision framing

- **Candidate A — minimal pinned Linux OCI image and distribution-authenticated bootstrap packages (recommended):** use an immutable official distribution image, fixed signed package snapshot, exact package pins and offline unprivileged build. This offers a compact, inspectable trust chain and supports P1 repeatability without requiring a separate machine.
- **Candidate B — host-native compiler/toolchain:** reject for the controlled build. Host installations, PATH resolution, system libraries, local timezone data and package updates create ambient inputs that are difficult to close and reproduce.
- **Candidate C — build the bootstrap compiler from source as part of this same procedure:** defer. This creates a recursive bootstrap/trust problem and expands scope without a demonstrated need. It may be proposed separately if Candidate A cannot satisfy documented requirements.
- **Candidate D — arbitrary prebuilt compiler binary downloaded from an unverified third-party source:** reject. A version string or checksum supplied by the same untrusted delivery channel is not sufficient publisher authenticity or provenance.

Candidate A is recommended as the simplest policy that satisfies DG-O19's controlled-input and P1 requirements while keeping bootstrap trust explicit.

### 35.7 Exact selections deliberately deferred

DG-O22 does NOT select:
- a named Linux distribution or release;
- a specific OCI image, image digest, registry namespace, or container engine/version;
- a bootstrap compiler family/version/package build;
- exact linker, assembler, make/build-system, SDK, libc, header or library versions;
- target architecture, ABI, or cross-compilation configuration;
- exact package snapshot date/URL or repository signing-key fingerprint;
- exact build commands, compiler flags, environment-variable values, timestamp/path normalization mechanisms, or build scripts;
- a CI provider, runner class, evidence storage location, or release-signing tool.

Those values require a later evidence-backed toolchain lock/build-procedure proposal. They MUST be selected together as a compatible, closed set, not independently guessed or copied from a host machine.

### 35.8 Required evidence and acceptance gates

A future implementation/build proposal MUST provide:
1. Official base-image publisher identity, immutable digest and provenance/authenticity evidence.
2. Immutable package snapshot identity, repository metadata/signature evidence and package inventory.
3. Bootstrap compiler and complete material toolchain package identities, versions, architectures and digests.
4. Trust-anchor/keyring identity and evidence that package signatures were validated under the distribution's documented trust mechanism.
5. Environment manifest covering image, container runtime, host kernel/architecture, ABI, locale, timezone, filesystem/path assumptions and relevant environment variables.
6. Exact source archive identities and DG-O21 signature-verification evidence for the IANA source inputs.
7. Exact build configuration, commands, flags, scripts and their digests, once separately selected.
8. Evidence that the build ran unprivileged, without network access and without undeclared host compiler/timezone/package inputs.
9. Separate Build A/Build B clean workspace and output inventories, logs, exit codes, compiler output lengths and digests, and P1 comparison.
10. Functional compiler qualification and downstream TZif evidence required by DG-O19 and DG-O18.
11. Exact diff/scope evidence showing no EA source, strategy, parameters, parameter hash, CSV/Manifest schema, runtime loader, Trusted UTC provider, Broker Profile, Strategy Tester baseline, or PR #8 changes.

Acceptance gates:
- **DG22-G01 Base image identity:** official publisher and immutable digest are verified.
- **DG22-G02 Package trust:** immutable package source and signature-validation evidence are complete.
- **DG22-G03 Bootstrap compiler identity:** exact compiler package, architecture, version and digest are verified.
- **DG22-G04 Toolchain closure:** every material build input is pinned or explicitly justified.
- **DG22-G05 Environment control:** material host/container inputs are inventoried and controlled.
- **DG22-G06 Isolation:** unprivileged, clean, offline build with no undeclared host compiler/timezone/package inputs is evidenced.
- **DG22-G07 Source binding:** DG-O20 archive identities and DG-O21 signature-trust evidence are satisfied.
- **DG22-G08 P1 repeatability:** Build A/B satisfy DG-O19 using separate clean work/output directories in the same controlled environment.
- **DG22-G09 Compiler qualification:** compiler outputs pass DG-O19/DG-O18 functional and TZif fixture requirements.
- **DG22-G10 Scope integrity:** exact diff proves no prohibited runtime, EA, strategy, or unrelated PR changes.

Each gate MUST be reported PASS, FAIL, or NOT VERIFIED. A planning document or Owner approval is not build evidence; all gates remain NOT VERIFIED until supported by retained execution artifacts.

### 35.9 Explicit boundary

Even if DG-O22 is approved, it approves only the bootstrap-toolchain and build-environment policy. It does NOT:
- acquire, download, install, or provision a base image, package, compiler, toolchain, container engine, or other build input;
- select actual distribution/image/package/compiler versions, digests, key fingerprints, architecture, build commands, or compiler flags;
- authorize building, installing, distributing, or executing `zic`;
- authorize generator, TZif parser, build-script, CI, package-provisioning, acquisition, or release-automation implementation;
- authorize timezone dataset generation, signing, publication, installation, activation, or rollback;
- select or deploy a production signing/verifying tool, key, trust service, registry, or network transport;
- authorize MQL5 loader, Trusted UTC provider, Broker Profile, Strategy Tester, trading integration, EA source, strategy, parameter, risk-control, or PR #8 changes;
- change DG-O01 through DG-O21, DG-O03's source archive, DG-O04 coverage/inventory, DG-O05 CSV, DG-O06 Manifest, DG-O07 signature policy, DG-O18 pipeline, or DG-O19 P1/P2/P3 requirements.

Any actual provisioning, toolchain pinning, build command selection, compiler build, implementation, or dataset release requires a separately scoped evidence-backed proposal and explicit Project Owner authorization.

### 35.10 Formal Owner decision record

- **Decision ID:** DG-O22
- **Decision:** OWNER-APPROVED (2026-12-26).
- **Approved proposal:** Candidate A — adopt Sections 35.1–35.9: minimal immutable Linux OCI build image; distribution-authenticated, version-pinned bootstrap packages; complete material toolchain inventory; unprivileged and offline controlled build; host compiler/timezone/package isolation; and P1 same-environment repeatability under DG-O19.
- **Owner statement:** “Setuju seluruh rekomendasi DG-O22 — Candidate A.”
- **Owner note:** “Tidak ada.”
- **Deferred selections:** no Linux distribution/release, OCI image/digest, container engine/version, bootstrap compiler/toolchain package versions, architecture/ABI, package snapshot, signing-key fingerprint, exact commands, flags, or scripts are selected by this approval.
- **Implementation boundary:** policy approval only; no image/package/compiler acquisition or installation, toolchain pinning/provisioning, zic build/execution, build-script/CI implementation, dataset generation/release, runtime integration, or EA/strategy changes.
## 36. Proposed Exact Toolchain Version and Compatibility Matrix — DG-O23

**Status:** PROPOSED — Project Owner decision required. This section proposes a concrete, evidence-backed candidate set for DG-O22's approved Candidate A environment. It is a version-selection proposal, not a toolchain lock, procurement instruction, or implementation authorization.

### 36.1 Selection objective and governing constraints

DG-O23 narrows DG-O22's deliberately open selections into one coherent candidate set for building the `zic` executable from the DG-O20-pinned `tzcode2026f.tar.gz`, paired with the DG-O03-pinned `tzdb-2026f.tar.lz`.

The candidate must:
- use a current Debian stable release rather than testing/unstable or a floating distribution alias;
- use the distribution's authenticated package ecosystem and a fixed package snapshot;
- use a native Linux GNU toolchain with a clearly identified target architecture;
- keep compiler, assembler, linker, C runtime headers, and build utility within one distribution release/package closure;
- build only the required `zic` tool, without introducing a runtime dependency into the GoldScalper EA;
- remain compatible with DG-O19 P1 same-environment repeatability and DG-O22's unprivileged/offline/host-isolated build policy.

### 36.2 Candidate A — Debian 13.8 / GCC 14 toolchain

**Recommendation:** Candidate A — Debian 13.8 (Trixie), minimal official Debian OCI image, native `linux/amd64` (x86_64) target, using the following Debian stable package versions as the proposed direct toolchain pins.

| Layer | Proposed exact identity | Role / compatibility rationale | Status |
|---|---|---|---|
| Distribution | Debian GNU/Linux 13.8 (Trixie), stable | Current stable baseline at proposal date; fixed release family with security-maintenance lifecycle. | Proposed |
| OCI image | Official Debian minimal `13.8-slim` image, platform `linux/amd64` | Minimal Debian userspace; must be resolved to an immutable OCI manifest/index digest and platform-specific image digest before any use. | Digest NOT VERIFIED |
| Target | `x86_64-linux-gnu` / Debian `amd64` | Native build target; avoids cross-toolchain complexity for this bounded compiler build. | Proposed; Owner confirmation required |
| C compiler | Debian package `gcc-14` version `14.2.0-19` | GCC 14.2 toolchain supplied by Debian 13; C compiler for `zic`. | Proposed; package digest NOT VERIFIED |
| Assembler/linker | Debian package `binutils` version `2.44-3` | Provides GNU assembler, linker and binary utilities for amd64; aligns with the Debian 13 package set. | Proposed; package digest NOT VERIFIED |
| Build utility | Debian package `make` version `4.4.1-2` | GNU Make used to invoke the upstream tzcode Makefile. | Proposed; package digest NOT VERIFIED |
| C development environment | Debian package `libc6-dev` version `2.41-12+deb13u6` | glibc development headers and link-time interfaces for native amd64 build. Exact package revision must be frozen in the same snapshot as the compiler and linker. | Proposed; package digest NOT VERIFIED |

The versions above are direct package candidates, not a complete package closure. Their exact transitive dependencies (including GCC base/preprocessor/target packages, runtime libraries, binutils libraries, and required system packages) MUST be resolved from one immutable Debian 13.8-compatible repository snapshot and recorded with package version, architecture, repository identity, and package digest. No package may be silently upgraded to a newer revision during either P1 build.

### 36.3 Compatibility assessment

| Compatibility dimension | Assessment | Evidence / remaining qualification |
|---|---|---|
| tzcode 2026f source to GCC 14.2 | Plausible compatible candidate | Upstream tzcode Makefile defines a conventional C compiler/build interface and a `zic` target. Actual compilation against the exact DG-O20 archive has NOT been executed or verified. |
| GCC 14.2 to Binutils 2.44 | Distribution-coherent candidate | Both are Debian 13 stable packages; exact package dependency closure and linker invocation remain to be captured from the immutable snapshot. |
| GCC 14.2 to glibc 2.41 headers | Distribution-coherent candidate | `libc6-dev` must match the same Debian package snapshot and architecture. Actual compile/link test remains NOT VERIFIED. |
| GNU Make 4.4.1 to tzcode Makefile | Expected build-interface fit | Upstream Makefile uses standard Make targets and overridable compiler variables. Actual `make zic` invocation and environment must be qualified from the exact archive. |
| Native amd64 execution | Candidate is internally aligned | Image platform, compiler target triple, package architecture and output ELF architecture must be checked for consistency. |
| tzdb 2026f data compatibility | Version pairing is explicit | DG-O20 pairs tzcode 2026f with tzdb 2026f. The resulting `zic` behavior, warnings, generated TZif structure, and required future-rule coverage remain subject to DG-O18/DG-O19 fixtures and semantic qualification. |

**Important:** this is a source/package-level compatibility assessment, not proof that this compiler set successfully builds or correctly processes the selected tzdb data. No claim of successful compilation, semantic correctness, or reproducibility is made at DG-O23 proposal time.

### 36.4 Exact identities still required before a toolchain lock

The following are intentionally not fabricated or inferred from version labels:
- official OCI registry reference, immutable multi-platform index digest, and exact `linux/amd64` image manifest digest;
- immutable Debian package snapshot identifier, signed repository metadata identity, repository signing-key trust evidence, and snapshot timestamp;
- SHA-256 (and retained package metadata) for every direct and transitive `.deb` package;
- complete package closure and installed-package inventory, including exact versions and architectures;
- container engine/runtime exact version and host kernel/architecture evidence;
- exact compiler/linker commands, `CC`/`CFLAGS`/`LDFLAGS`, Make variables, and environment normalization;
- whether the source archive requires any additional build-time utility beyond the selected direct toolchain packages; any such utility must be justified, pinned and included in the closure.

Image and package digests must be obtained from the actual official registry/repository metadata and verified during a separately authorized acquisition/verification step. A tag such as `13.8-slim`, a package version string, or a web search result is not a substitute for immutable digest evidence.

### 36.5 Alternatives considered

- **Candidate A — Debian 13.8 / GCC 14.2 / Binutils 2.44 / Make 4.4.1 (recommended):** one stable distribution release and a compact native toolchain with package versions identifiable in Debian's package archive.
- **Candidate B — Debian testing/Forky or unstable/Sid:** not recommended for the baseline because the package set is moving and introduces avoidable version churn for a controlled build.
- **Candidate C — Debian 12 / GCC 12.2 legacy toolchain:** not recommended as the new baseline because Debian 12 is oldstable and its standard support phase has ended; it remains a fallback only if a documented compatibility test demonstrates a specific issue with Candidate A.
- **Candidate D — mixed-distribution compiler/linker/runtime packages:** rejected because mixing package ecosystems weakens dependency closure and provenance.

### 36.6 Proposed acceptance gates

- **DG23-G01 Distribution identity:** Debian 13.8 stable baseline is confirmed against official release records.
- **DG23-G02 Image identity:** official OCI publisher, immutable index digest, platform manifest digest, and `linux/amd64` selection are verified.
- **DG23-G03 Direct package pins:** GCC, Binutils, Make, and libc development package versions match the proposal or an explicitly approved revision.
- **DG23-G04 Package closure:** every transitive package is pinned by exact version, architecture, repository snapshot and digest; no floating dependency remains.
- **DG23-G05 Trust evidence:** OCI and Debian package provenance/signature verification satisfies DG-O21/DG-O22 trust boundaries without conflating IANA archive signing keys with Debian package-signing keys.
- **DG23-G06 Architecture coherence:** image, compiler target triple, package architectures and produced `zic` executable architecture agree.
- **DG23-G07 Build compatibility:** exact tzcode 2026f source successfully builds the intended `zic` target under the selected pinned environment; retain full command, logs, exit status and output digest.
- **DG23-G08 Functional qualification:** produced `zic` passes DG-O18/DG-O19 semantic, TZif, alias, coverage and golden-fixture checks.
- **DG23-G09 P1 repeatability:** separate clean Build A/Build B executions meet DG-O19 P1 with identical pinned inputs and materially identical environment.
- **DG23-G10 Scope integrity:** no generator/runtime/EA/strategy/parameter/CSV/Manifest/Trusted UTC/Profile/Strategy Tester/PR #8 change is included.

All gates remain NOT VERIFIED until supported by retained evidence. A future exact revision change to any direct package, transitive dependency, image, architecture, or build tool requires a documented compatibility impact assessment and Owner approval before it replaces the selected baseline.

### 36.7 Explicit boundary

Even if DG-O23 is approved, it approves only the proposed version-selection baseline and compatibility direction. It does NOT:
- authorize downloading, acquiring, importing, installing, provisioning, or executing the OCI image, Debian packages, container engine, compiler, linker, or other tools;
- authorize selecting or accepting an OCI digest, package digest, package-signing key, repository snapshot, or trust anchor based solely on this proposal;
- authorize running `zic`, compiling tzcode, executing build commands, or creating Build A/Build B evidence;
- authorize generator, TZif parser, build script, CI, acquisition, package provisioning, or release automation implementation;
- authorize timezone dataset generation, signing, publication, installation, activation, or rollback;
- authorize MQL5 loader, Trusted UTC provider, Broker Profile, Strategy Tester, EA source, trading strategy, parameter, risk-control, or PR #8 changes;
- change DG-O01 through DG-O22, the tzdb/tzcode 2026f source selection, CSV/Manifest schema, coverage, signature policy, or DG-O19 P1/P2/P3 requirements.

Any image/package acquisition, digest verification, provisioning, build execution, exact command/flag selection, implementation, or dataset release requires a separately scoped authorization from the Project Owner.

### 36.8 Project Owner decision record

- **Decision ID:** DG-O23
- **Decision:** OWNER-APPROVED (2026-12-26).
- **Approved proposal:** Candidate A — adopt the Debian 13.8 (Trixie) minimal official OCI image candidate, native Linux `amd64`/x86_64 GNU target, GCC `14.2.0-19`, Binutils `2.44-3`, GNU Make `4.4.1-2`, and `libc6-dev` `2.41-12+deb13u6` candidate baseline and compatibility direction described in Sections 36.1–36.6.
- **Owner statement:** “Setuju seluruh rekomendasi DG-O23 — Candidate A.”
- **Owner note:** “Tidak ada.”
- **Outstanding evidence:** immutable OCI image/index and platform-specific digest; immutable Debian package snapshot and signed metadata identity; direct and transitive package versions, architectures and digests; complete dependency closure; container engine/runtime version; exact build commands/flags; and actual tzcode 2026f compilation, functional qualification and DG-O19 P1 repeatability evidence. These remain NOT VERIFIED and must be established in a separately authorized evidence step.
- **Implementation boundary:** candidate-baseline approval only. No OCI/package acquisition, key/trust-anchor selection, provisioning, installation, toolchain execution, `zic` build, Build A/Build B execution, build-script/CI/generator/parser implementation, dataset release, runtime integration, or EA/strategy changes are authorized.

## 37. Proposed Immutable Image, Package Snapshot and Dependency Closure Evidence Plan — DG-O24

**Status:** PROPOSED — Project Owner decision required. DG-O24 defines how future evidence will establish the identity, authenticity, immutability and completeness of the DG-O23-approved candidate build inputs. It is an evidence plan only; it does not acquire or verify any live artifact.

### 37.1 Purpose and decision lineage

DG-O24 operationalizes the outstanding evidence items from DG-O22 and DG-O23 without changing their approved scope:
- DG-O22 requires an official immutable OCI build image, distribution-authenticated package inputs, complete material toolchain inventory, an unprivileged/offline controlled build, and P1 repeatability.
- DG-O23 approves the candidate baseline: Debian 13.8 (Trixie) minimal official OCI image candidate, native Linux `amd64`/x86_64 GNU target, GCC `14.2.0-19`, Binutils `2.44-3`, GNU Make `4.4.1-2`, and `libc6-dev` `2.41-12+deb13u6`.
- DG-O24 defines evidence collection, verification records, closure completeness and acceptance gates for those inputs. It does not silently promote candidate labels or package versions into verified immutable identities.

### 37.2 Evidence domains — keep trust chains separate

Three independent evidence domains MUST be maintained. A digest establishes byte identity, not by itself publisher authenticity or authorization.

**A. OCI image identity and publisher evidence**
- Record the official OCI registry hostname, namespace/repository, exact image reference/tag used only as a human-readable locator, requested platform (`linux/amd64`), retrieval timestamp, and registry response metadata.
- Resolve and retain the OCI image index/manifest-list digest and the platform-specific `linux/amd64` image manifest digest. Record media types, manifest sizes, config digest, layer digests and sizes, and the relationship between index and selected platform manifest.
- Recompute or independently verify content digests over the exact OCI manifest/config/layer bytes using the OCI digest algorithm; confirm the selected platform descriptor actually identifies `linux/amd64` and the expected OS/architecture.
- Record the official publisher/source relationship and the method used to establish that the registry repository is the intended Debian-published image. TLS/registry endpoint identity, official Debian publication references, and any available publisher signature/provenance/attestation are separate evidence fields.
- If no publisher signature or provenance attestation is available for the selected image, record that absence explicitly. Do not claim cryptographic publisher signing based only on a matching OCI digest, a familiar repository name, or HTTPS transport.
- Pin the platform-specific manifest digest for execution; retain the index digest as provenance context. A mutable tag MUST NOT be used as the build input pin.

**B. Debian package-repository trust and snapshot identity**
- Identify the exact immutable Debian package snapshot timestamp/identifier and the official snapshot/repository endpoint from which package indexes and `.deb` files would be resolved.
- Retain the exact `InRelease` bytes, or the exact `Release` plus detached `Release.gpg` bytes where that repository form is used; record retrieval URL, timestamp, byte length and SHA-256.
- Verify the repository metadata signature using the Debian archive keyring/trust mechanism appropriate to the selected Debian release. Record keyring package/source identity, key fingerprints, verification tool/version, exact verification procedure, signature result and relevant validity/revocation status.
- Verify the signed Release metadata's checksums for the exact `Packages` index files used for the selected architecture and repository components. Retain the exact index bytes and their SHA-256/size.
- For each `.deb`, verify its exact byte length and SHA-256 against the corresponding authenticated package index entry. Retain package filename, package name, version, architecture, repository component, index identity, download URI, size and digest.
- Debian archive signing keys and trust anchors are a distinct trust domain from IANA release-signing keys governed by DG-O20/DG-O21, and distinct from DG-O07's runtime Ed25519 dataset-signing registry. No keyring or fingerprint may be reused or conflated without a separately approved basis.
- Snapshot immutability and signed metadata validity are separate checks: a fixed timestamp alone does not prove authenticity; a valid signature alone does not make a moving repository reference immutable.

**C. Complete package closure and dependency identity**
- Resolve the package closure only against the selected immutable Debian snapshot and the approved `linux/amd64` architecture. Record the package solver/tool identity and version, exact resolution inputs, repository configuration, architecture settings, and relevant package preferences.
- Include the direct packages approved in DG-O23 and every required transitive dependency, including compiler subpackages, GCC runtime/development components, binutils components/libraries, libc development/runtime components, Make, and any additional utility proven necessary by the future build procedure.
- Record for every package: package name, exact version/revision, architecture, source repository/component, package filename, authenticated Packages-index identity, byte length, SHA-256, dependency relationships, and whether it is direct or transitive.
- Capture both the resolved dependency graph and a deterministic, machine-readable package lock/inventory. Preserve the original authenticated package index separately; the derived lock does not replace its source evidence.
- Reject unresolved, virtual, unversioned, architecture-ambiguous, unavailable, or repository-fallback dependencies unless explicitly resolved and justified in an Owner-reviewed change.
- No dependency may be fetched from testing, unstable, a third-party repository, an unpinned URL, or the host system to fill a gap silently.
- Include all material build inputs, not merely packages labelled compiler. If an input can affect compiler output or build behavior, it must be pinned or explicitly excluded with a reason and evidence.

### 37.3 Required evidence bundle

The future evidence package MUST be versioned and immutable after acceptance. It SHOULD contain:

1. `oci-image-identity.json`: registry/repository identity, reference/tag locator, index digest, selected platform manifest digest, platform descriptor, config/layer digests and sizes, media types, retrieval metadata and publisher/provenance evidence.
2. `oci-image-verification.txt`: exact digest verification method/tool/version, verification output and result; separate record of signature/attestation availability or absence.
3. `debian-snapshot-identity.json`: snapshot identifier/timestamp, official endpoint, suite/codename, components, architecture, retrieval time and immutable source references.
4. `debian-inrelease` or `debian-release` plus `debian-release.gpg`: exact authenticated repository metadata bytes as applicable, with recorded byte lengths and SHA-256 values.
5. `debian-key-trust.json`: Debian archive keyring identity, key fingerprints, trust source, verification tool/version, verification procedure and signature-validation result. No private keys are included.
6. `packages-index/`: exact authenticated `Packages` index files and metadata linking each index to the signed Release checksums.
7. `package-lock.json`: complete direct/transitive package inventory, exact versions, architecture, repository component, dependency edges, `.deb` filenames, byte lengths and SHA-256 digests.
8. `package-digests.txt`: deterministic digest list for every acquired package artifact, including the filename and SHA-256.
9. `resolver-record.json`: package resolver identity/version, exact resolution command/options, architecture, package source configuration, selected snapshot and dependency-resolution output.
10. `toolchain-inventory.json`: material installed toolchain/runtime/build packages and versions, compiler identity output, target triple, architecture/ABI, and explicit mapping to package-lock entries.
11. `evidence-index.json`: schema/version, evidence bundle ID, creation timestamp, source revision, file list, byte lengths, SHA-256 digests, verification status and cross-references.
12. `exceptions-and-gaps.md`: any unavailable provenance, missing attestation, unsupported metadata, package omission or unresolved dependency. An unresolved material gap prevents acceptance; it must not be hidden as a warning.

Evidence files must not contain credentials, private signing keys, access tokens, broker account data, or unrelated host/user files. Evidence records should be reproducible from retained bytes and exact procedure, without embedding secrets.

### 37.4 Verification sequence

The future authorized evidence activity MUST follow this order:

1. Confirm the approved DG-O23 candidate identity and scope before contacting any registry or package repository.
2. Resolve the official OCI reference to an index digest and platform-specific `linux/amd64` manifest digest; verify manifest relationships and content digests; record publisher/provenance evidence separately.
3. Identify one immutable Debian package snapshot suitable for the approved Debian 13.8 package versions and target architecture. If no single snapshot contains the approved direct package versions and a coherent dependency closure, stop and return a version/snapshot compatibility proposal to the Project Owner.
4. Validate the Debian repository metadata signature under the Debian archive trust chain. Fail closed if the keyring identity, trust path, signature validity or required metadata cannot be established.
5. Validate authenticated Release-to-Packages index checksums and preserve the exact index bytes.
6. Resolve the full direct/transitive package closure using only the selected snapshot and architecture. Produce a deterministic lock and dependency graph.
7. Validate every package artifact's filename, package metadata, version, architecture, byte length and SHA-256 against the authenticated index.
8. Reconcile the resolved package inventory against DG-O23's direct pins and DG-O22's material-toolchain closure. Explain every additional package and every non-package input.
9. Recompute the evidence-bundle file digests and verify internal cross-references; independently review that all recorded hashes correspond to retained bytes.
10. Report every DG24 gate PASS, FAIL or NOT VERIFIED, and preserve failures, warnings, missing evidence and exact source bytes without silently refreshing or replacing them.

After evidence acceptance, the immutable OCI and package inputs may be considered candidates for a separately authorized provisioning/build stage. This evidence plan does not itself authorize that later stage.

### 37.5 Acceptance gates

- **DG24-G01 OCI source identity:** official Debian image repository/source relationship is evidenced; registry endpoint and exact reference are recorded.
- **DG24-G02 OCI immutable identity:** OCI index and `linux/amd64` platform manifest digests, media types, config/layer identities and sizes are recorded and content-verified.
- **DG24-G03 OCI publisher evidence:** available publisher signature/provenance is verified; if none exists, absence and compensating source-identity evidence are explicitly recorded without overstating assurance.
- **DG24-G04 Snapshot immutability:** one immutable Debian snapshot identity is fixed and all package indexes resolve only from that snapshot.
- **DG24-G05 Debian repository authenticity:** exact Release/InRelease metadata signature validates under the correct Debian archive trust chain; trust material and verification evidence are retained.
- **DG24-G06 Package-index integrity:** signed Release metadata authenticates the exact Packages index bytes used for the selected architecture/components.
- **DG24-G07 Direct package pins:** all DG-O23 direct package names, exact versions and architecture match the approved candidate baseline, or a separately approved revision exists.
- **DG24-G08 Complete dependency closure:** all direct/transitive package dependencies and material build inputs are identified, pinned and resolved without floating or untrusted fallback sources.
- **DG24-G09 Package byte integrity:** each `.deb` byte length and SHA-256 matches its authenticated package-index entry; exact bytes and verification outputs are retained.
- **DG24-G10 Trust-domain separation:** Debian archive trust, OCI publisher/provenance evidence, IANA source-archive OpenPGP trust, and DG-O07 runtime Ed25519 trust are kept distinct.
- **DG24-G11 Evidence completeness:** required bundle artifacts, cross-references, deterministic inventory and evidence-index digests are complete and independently checkable from retained bytes.
- **DG24-G12 Scope integrity:** no compiler/toolchain installation, package provisioning, `zic` execution/build, generator/parser/CI implementation, dataset release, runtime integration, EA/strategy or PR #8 change occurs as part of DG-O24.

Every gate MUST be marked PASS, FAIL or NOT VERIFIED. A proposed procedure, Owner approval, URL, package version, OCI tag, or unverified checksum is not execution evidence. Missing material evidence means NOT VERIFIED and blocks acceptance.

### 37.6 Failure handling and change control

- If the OCI tag no longer resolves, resolves to a different digest, or has an unexpected platform descriptor, do not silently follow the new image. Preserve the observed evidence and request Owner review.
- If the Debian snapshot is unavailable, incomplete, or cannot supply the approved package versions and full closure, do not mix snapshots or use a current repository as a fallback. Return a version/snapshot compatibility impact proposal.
- If Release/InRelease signature validation fails, key trust is ambiguous, metadata expires or is revoked/invalid under the applicable policy, or a Packages checksum mismatches, stop and fail closed.
- If any `.deb` digest or byte length mismatches authenticated metadata, quarantine the evidence set; do not install or use the package.
- If the dependency solver selects a different version, architecture, repository, or dependency edge than the recorded lock, regenerate only under a separately controlled evidence revision and explain the change; never overwrite the accepted evidence bundle.
- Any change to the OCI digest, snapshot identity, direct package version, transitive package version, architecture, ABI, toolchain input or repository trust anchor requires a new evidence revision and documented compatibility impact assessment. Owner approval is required before adopting a changed baseline.
- Historical evidence remains immutable. Corrections are append-only with a superseding evidence revision and explicit linkage to the superseded record.

### 37.7 Explicit boundary

Even if DG-O24 is approved, it approves only this evidence plan and its verification gates. It does NOT:
- authorize contacting OCI registries or Debian repositories, resolving live tags, retrieving metadata, downloading image layers, package indexes, `.deb` archives, keys or signatures;
- authorize importing, trusting, deploying, rotating or revoking any key, keyring, trust anchor, registry credential or signing identity;
- authorize selecting a live OCI digest, Debian snapshot timestamp, package digest or dependency revision as the final locked input without a separately reviewed evidence result and explicit Owner decision;
- authorize installing/provisioning packages or images, invoking a container engine, running a compiler, executing `zic`, or conducting Build A/Build B;
- authorize build scripts, package resolver automation, acquisition scripts, CI, generator, TZif parser, signature verifier, runtime loader, Trusted UTC provider or release automation implementation;
- authorize timezone dataset generation, signing, publication, installation, activation or rollback;
- change DG-O01 through DG-O23, the approved DG-O23 candidate package versions, DG-O20/DG-O21 IANA source trust policy, DG-O07 Ed25519 runtime trust policy, CSV/Manifest schema, Broker Profile, Strategy Tester, EA source, trading strategy, parameters, risk controls or PR #8.

Actual registry/repository access, artifact acquisition, verification execution, provisioning, installation or build requires a separate, explicit, narrowly scoped Project Owner authorization after DG-O24 is approved.

### 37.8 Project Owner decision record

- **Decision ID:** DG-O24
- **Decision:** OWNER-APPROVED (2026-12-26).
- **Approved proposal:** adopt the complete evidence plan and acceptance gates DG24-G01 through DG24-G12 in Sections 37.1–37.7, including separate OCI identity/publisher evidence, Debian snapshot and archive-metadata signature verification, authenticated Packages-index integrity, full direct/transitive package closure, per-package SHA-256/byte-length verification, distinct trust domains, immutable evidence bundle and fail-closed change handling.
- **Owner statement:** “Setuju seluruh rekomendasi DG-O24.”
- **Owner note:** “Tidak ada.”
- **Implementation boundary:** evidence-plan approval only. No OCI registry or Debian repository access, metadata/artifact download, key/keyring import or trust, package resolution/acquisition, provisioning, installation, container execution, toolchain execution, `zic` build, Build A/Build B, scripts/CI/generator/parser implementation, dataset release, runtime integration, or EA/strategy changes are authorized. Any execution requires a separately scoped explicit Owner authorization.


## 39. Proposed Debian Archive Trust Bootstrap Policy — DG-O26A

**Status:** PROPOSED — Project Owner decision required. This proposal defines how the project may establish and accept a dedicated Debian archive-signing trust anchor before a later authorized Debian repository evidence run. It does not authorize retrieving key material, importing or accepting a key, changing a trust store, contacting Debian services, or verifying repository metadata.

### 39.1 Purpose and decision lineage

DG-O26A addresses the prerequisite identified before ERA-01: the current Windows acquisition environment has no Debian archive trust configuration that the Project Owner has approved for this project. The absence is an explicit **TRUST NOT ESTABLISHED** state; it MUST NOT be treated as an empty-but-valid keyring or silently filled from the host's ambient trust store.

This proposal supplements, and does not change:
- DG-O21's IANA release-signing OpenPGP trust policy. IANA source-archive signing keys and Debian archive signing keys are different trust domains and MUST NOT be substituted for one another.
- DG-O22's distribution-authenticated bootstrap toolchain policy.
- DG-O23's Debian 13.8 (Trixie), `linux/amd64` candidate toolchain baseline and direct package-version candidates.
- DG-O24's OCI identity, Debian snapshot authenticity, Packages-index integrity, dependency-closure and evidence-bundle requirements.
- DG-O25's requirement for a complete, explicit, per-run ERA before acquisition or verification.

DG-O26A is a policy proposal only. Its approval would not create an ERA, accept a fingerprint, establish a trust anchor, or authorize an evidence run.

### 39.2 Recommended trust-bootstrap model — Candidate A

**Candidate A — independently corroborated full-fingerprint pinning, explicit Owner acceptance, and a dedicated project-scoped verification keyring — is recommended.**

The trust-bootstrap process MUST separate the following events:

1. **Candidate discovery:** identify the Debian archive signing key or keys relevant to the exact Debian archive metadata and snapshot scope. Discovery is not trust.
2. **Independent identity corroboration:** obtain the complete primary-key fingerprint and relevant signing-subkey identity/binding from at least two channels whose administrative control and publication path are demonstrably independent for the purpose of this verification.
3. **Evidence review:** preserve the source references, exact fingerprint strings, retrieval timestamps, key/subkey relationships, key algorithms, validity/revocation information and a written channel-independence assessment.
4. **Owner acceptance:** require an explicit Project Owner decision accepting the exact full fingerprint(s), their intended Debian archive role, and the evidence revision. No key becomes trusted merely because two sources were found.
5. **Controlled trust-store construction:** only after Owner acceptance and a separately authorized operation may the accepted public certificate material be placed into a dedicated, project-controlled verification keyring.
6. **Repository signature verification:** a later ERA may authorize verification of the exact Debian snapshot's `InRelease` or `Release` plus `Release.gpg` using only that accepted, isolated keyring.

A fingerprint corroboration result MUST NOT be inferred from a short key ID, UID/email, keyserver result, TLS transport alone, a signature's issuer key ID, or a key delivered beside the repository metadata it is intended to authenticate.

### 39.3 Independent corroboration requirements

The future evidence record MUST identify at least two fingerprint sources and explain why they are independent. The assessment MUST consider common administrative ownership, common publication infrastructure, shared upstream data feeds, and whether one source merely republishes the other.

Acceptable evidence candidates may include:
- an official Debian security/archive-key documentation channel that publishes the complete fingerprint and key role; and
- a separately administered Debian-controlled release, infrastructure, or source-control publication that independently records the same full fingerprint and key/subkey relationship.

These are source classes, not pre-approved URLs or evidence. DG-O26A does not assert that any particular pair has already been located or proven independent. Two URLs on the same site, mirrors of one document, search-engine snippets, or two pages copied from the same upstream announcement do not establish independence.

If the full fingerprint is unavailable, sources conflict, channel independence cannot be justified, the key role is ambiguous, or the signing-subkey relationship cannot be established, the result MUST remain **NOT VERIFIED** and the process MUST stop for Owner review.

### 39.4 Key scope, role and lifecycle

The trust record MUST be scoped to the exact Debian archive-signing purpose and repository family required by the later evidence run. It MUST distinguish:
- primary-key fingerprint from signing-subkey fingerprint/key ID;
- archive signing keys from Debian CD/image signing keys, developer upload keys, package maintainer keys, IANA keys, and GoldScalper's DG-O07 Ed25519 runtime keys;
- key identity from key validity, revocation state, expiration, and authorization for the signature's creation time.

The future trust record MUST retain, where available:
- full primary and signing-subkey fingerprints;
- key and subkey algorithms and sizes;
- key creation, expiration, revocation and binding information;
- intended archive role and applicable release/snapshot scope;
- exact certificate bytes and their SHA-256 digest and byte length;
- each corroboration source, captured evidence, timestamp and independence rationale;
- the Owner acceptance record and the exact trust-record revision.

Key rotation, replacement, revocation, expiration-policy changes, additional keys, or a change of archive role MUST NOT silently update an accepted trust record. Such changes require new evidence, explicit Owner review and a new or superseding trust decision. Historical verification evidence MUST preserve the exact key material and trust-record revision used at the time.

### 39.5 Dedicated keyring and verification isolation

After the exact fingerprint has been accepted and a separate execution authorization has been issued, the accepted key material MUST be installed only into a dedicated project-controlled verification keyring or equivalent isolated trust store.

The implementation/procedure MUST:
- avoid modifying Windows system trust, global GnuPG stores, host package-manager trust, or any unrelated user keyring;
- avoid using an ambient host trust store as an implicit fallback;
- constrain verification to the explicitly accepted Debian archive key(s) and the intended repository scope;
- record the keyring identity, contents, file digest, tool identity/version and verification invocation;
- prevent automatic key retrieval, keyserver refresh, trust-on-first-use, or unreviewed key replacement during verification;
- preserve the exact keyring and verification evidence as immutable, versioned evidence.

The exact keyring format/product, verification tool/version, command-line options, storage path, and key-certificate acquisition mechanism remain deliberately unselected. They require a later evidence-backed procedure and explicit authorization; this policy does not prescribe or execute them.

### 39.6 Repository metadata verification contract

A later separately approved evidence run MAY verify Debian repository metadata only when all of the following are true:
- the exact Debian archive signing fingerprint(s) have been accepted by the Project Owner;
- the dedicated keyring has been created under an explicit authorization and its identity/digest are recorded;
- the exact official Debian repository/snapshot, suite, component and architecture are within the ERA scope;
- the retained `InRelease` signature, or the detached `Release.gpg` signature over the exact `Release` bytes, validates under the accepted keyring and applicable key-validity policy;
- the authenticated Release metadata contains the exact Packages-index paths, sizes and checksums used by the evidence run;
- all raw metadata bytes, signature bytes, key material, trust record, tool identity, logs and verification results are retained and hash-linked.

A valid repository signature authenticates the signed metadata relative to the accepted Debian archive key. It does not by itself establish OCI publisher identity, package safety, toolchain compatibility, complete dependency closure, or permission to install or execute packages. DG24-G01 through DG24-G12 remain separately evaluated.

### 39.7 Fail-closed conditions

The trust-bootstrap and subsequent verification process MUST stop and report **NOT VERIFIED** or **FAIL**, as appropriate, if:
- no explicit authorization exists for the proposed retrieval, trust operation or verification activity;
- fewer than two qualifying independent fingerprint sources are available;
- full fingerprints disagree or are incomplete;
- the key's intended Debian archive role or signing-subkey binding is unclear;
- key status, revocation, expiration, or validity at signature creation time cannot be established under the approved policy;
- the repository signature is missing, malformed, invalid, ambiguous, or made by an unaccepted key;
- signed Release metadata and Packages-index checksums/byte lengths do not agree;
- a redirect, mirror, repository, suite, component, snapshot or architecture falls outside the exact authorization;
- a tool attempts ambient/global trust fallback, automatic key retrieval, key replacement, or another unapproved trust mutation;
- the evidence custody, exact-byte preservation, or trust-store isolation cannot be demonstrated.

No fallback to HTTPS-only acceptance, checksum-only acceptance, short key IDs, a key downloaded from the same untrusted repository, another repository, or a later snapshot is permitted without a new explicit Owner decision and applicable authorization.

### 39.8 Required evidence and Owner acceptance package

Before any trust anchor is accepted, the Project Owner MUST receive a review package containing:
1. the exact Debian archive role and intended repository/snapshot scope;
2. at least two complete fingerprint-source records and their independence assessment;
3. full primary-key and signing-subkey fingerprints and binding evidence;
4. key certificate identity, algorithm, validity and revocation evidence available at review time;
5. any discrepancies, warnings, unavailable evidence and residual risks;
6. proposed dedicated-keyring isolation and lifecycle controls;
7. a precise trust-record revision to be accepted;
8. a clear statement that acceptance authorizes trust policy only, not retrieval, import, repository access, signature verification, package acquisition, installation or build execution.

The Owner's acceptance MUST identify the exact fingerprint(s), role, evidence revision and date. A generic approval of the policy or of a source URL is not acceptance of a specific trust anchor.

### 39.9 Separate authorization stages and explicit boundary

DG-O26A defines three distinct governance stages:
- **Policy approval:** approval of this trust-bootstrap method only.
- **Trust-evidence run authorization:** a separate, exact-scope authorization to retrieve candidate public trust material and corroboration evidence for inspection. This authorization MUST explicitly identify permitted sources, bytes/metadata, environment, evidence destination, time boundary and stop conditions. Retrieval does not establish trust.
- **Trust-anchor acceptance and controlled keyring creation:** after review, a separate explicit Owner decision accepts exact fingerprint(s); any import/keyring creation or signature-verification execution requires a separately scoped authorization identifying the exact operation and destination.

No stage is implied by the previous stage. DG-O25's ordinary ERA cannot bypass these requirements or authorize a new trust anchor by default.

Approval of DG-O26A does NOT authorize:
- contacting Debian services, downloading key material, signatures, Release/InRelease metadata, Packages indexes, OCI metadata or artifacts;
- importing, accepting, trusting, deploying, rotating or revoking any key, certificate, keyring or trust anchor;
- creating or modifying any system/global/user trust store;
- verifying any Debian repository signature or resolving package dependencies;
- installing/unpacking/configuring packages, provisioning an image, invoking a container, executing a compiler or `zic`, or running Build A/Build B;
- implementing acquisition scripts, package resolver automation, CI, generator, TZif parser, verifier, loader, Trusted UTC provider or release automation;
- dataset generation/release/activation, Broker Profile or Strategy Tester changes, EA source, strategy, parameters, risk controls, CSV/Manifest changes, or PR #8.

All actual trust-material retrieval, trust-anchor acceptance, keyring creation and verification actions remain blocked until their respective separate Owner decisions and explicit scoped authorizations are complete.

### 39.10 Current prerequisite state

- Debian archive trust configuration for this project: **NOT AVAILABLE / NOT ESTABLISHED** in the intended Windows acquisition environment, as confirmed by the Project Owner on 2026-12-27.
- Accepted Debian archive signing fingerprint(s): **NONE**.
- Dedicated project Debian verification keyring: **NOT CREATED**.
- Debian repository signature verification: **NOT AUTHORIZED / NOT EXECUTED**.
- ERA-01: **NOT ISSUED**.
- No external Debian/OCI access, trust-material retrieval, key import/acceptance, package resolution/acquisition, or verification has been performed under this proposal.

### 39.11 Project Owner decision record

- **Decision ID:** DG-O26A
- **Decision:** **OWNER-APPROVED — Candidate A** (2026-12-27).
- **Approved proposal:** adopt the complete Debian archive trust-bootstrap policy in Sections 39.1–39.10, including independently corroborated full-fingerprint pinning through at least two demonstrably independent channels; explicit Owner acceptance of exact fingerprint(s) and Debian archive role; dedicated project-scoped verification keyring; no ambient/global trust fallback; fail-closed key lifecycle and repository-signature verification.
- **Owner statement:** “Setuju rekomendasi DG-O26A — Candidate A.”
- **Owner note:** Not provided.
- **Approval boundary:** policy approval only. It does not identify or accept any actual key fingerprint, authorize external access or trust-material retrieval, create/import a keyring, verify repository metadata, issue ERA-01, or authorize package acquisition, provisioning, installation, container/toolchain execution, `zic` build, Build A/Build B, implementation, dataset release, runtime integration, or EA/strategy changes.

## 38. Proposed Evidence Execution Authorization and Acquisition Procedure — DG-O25

**Status:** PROPOSED — Project Owner decision required. DG-O25 defines the controlled authorization workflow for executing the DG-O24 evidence plan. It separates approval of the procedure from authorization of a particular evidence run. It does not itself authorize registry/repository access, trust establishment, artifact acquisition, provisioning, installation, or build execution.

### 38.1 Purpose and decision lineage

DG-O25 provides a bounded path from the approved evidence plan to a verifiable evidence bundle:
- DG-O22 establishes the approved bootstrap-toolchain/build-environment policy.
- DG-O23 selects the Debian 13.8 (Trixie), `linux/amd64` candidate toolchain baseline and direct package-version candidates.
- DG-O24 defines the immutable OCI identity, Debian snapshot authenticity, package-index integrity, complete dependency closure, package-byte verification, evidence bundle, and DG24-G01 through DG24-G12.
- DG-O25 defines who may authorize a specific evidence run, what that run may retrieve or execute, what must be retained, and when work must stop and return to the Project Owner.

DG-O25 does not alter any of those approved technical baselines. A change to an image digest, snapshot, package version, architecture, repository trust anchor, or dependency closure remains subject to the change-control requirements in Section 37.6.

### 38.2 Two distinct Owner decisions — procedure approval is not execution approval

Two separate decisions MUST be recorded:

1. **DG-O25 procedure decision:** the Project Owner approves or rejects the authorization and acquisition procedure in Sections 38.1–38.8. Approval establishes the governance mechanism only. It does not permit tools to contact external services or acquire evidence.
2. **Evidence Run Authorization (ERA):** before each evidence run, the Project Owner issues a separate, explicit authorization record under the approved procedure. The ERA MUST be complete, bounded, and approved before any external registry/repository access, metadata retrieval, package resolution, key-material acquisition, or artifact download begins.

No implicit, standing, blanket, or retroactive authorization is permitted. An ERA applies only to its named run and exact scope. A new image reference, platform, Debian snapshot, repository component, architecture, trust anchor, or material scope expansion requires a new or amended ERA approved before the changed activity.

### 38.3 Mandatory contents of an Evidence Run Authorization

Each ERA MUST contain all of the following fields. A missing or ambiguous field means the run is NOT AUTHORIZED:

| Field | Required content |
|---|---|
| ERA ID and revision | Unique immutable identifier, revision, and creation date |
| Owner authorization | Exact approval statement and recorded Project Owner decision |
| Purpose and linked decisions | DG-O22, DG-O23, DG-O24 and the DG24 gates being evidenced |
| OCI scope | Exact official registry hostname, repository/image reference, requested platform (`linux/amd64`), and whether manifest metadata only or image config/layers may be retrieved |
| Debian scope | Exact official repository/snapshot candidate, suite/codename, components, architecture, and permitted metadata/package paths |
| Trust-material scope | Whether existing pre-trusted Debian archive trust material may be used; whether public trust-material bytes may be retrieved for inspection; explicit prohibition or separate authorization for importing/accepting a new trust anchor |
| Permitted operations | Explicit allowlist selected from Section 38.4, including whether dependency resolution and `.deb`/OCI layer downloads are permitted |
| Execution environment | Named workstation or isolated acquisition environment, OS/platform, tool identities/versions where known, and network boundary |
| Evidence destination | Exact repository/workspace location or controlled evidence store, access restrictions, and immutable retention method |
| Time boundary | Start condition and expiry/revocation condition; authorization ends when the run is closed or its scope changes |
| Stop conditions | Applicable conditions from Section 38.7 and the person/process to notify |
| Expected outputs | Exact evidence bundle items and DG24 gate mapping expected from this run |

ERA records MUST be versioned and retained with the resulting evidence. Secrets, credentials, private keys, personal data, broker account data, and unrelated host files MUST NOT be included.

### 38.4 Permitted acquisition and verification operations — only when explicitly allowlisted in an ERA

An ERA MAY authorize one or more of the following bounded operations. None is enabled merely by DG-O24 or DG-O25 procedure approval:

**A. OCI metadata and image-byte acquisition**
- Query the named official OCI registry/repository for the exact authorized image reference and requested platform.
- Retrieve and retain the OCI index/manifest, platform manifest, config and layer bytes only to the extent explicitly authorized by the ERA.
- Recompute content digests and verify descriptor relationships and platform identity against retained bytes.
- Record publisher/source references and available signature/provenance/attestation evidence or its absence.
- Do not follow a mutable tag to a changed digest without stopping for Owner review; the ERA does not pre-approve a newly observed digest as the final locked input.

**B. Debian repository metadata and package acquisition**
- Query only the named official Debian snapshot/repository and authorized suite, components and architecture.
- Retrieve and retain exact `InRelease`, or `Release` plus `Release.gpg`, and the exact `Packages` index files required by the authorized scope.
- Verify Release-to-Packages checksums and record exact byte lengths and SHA-256 values.
- Resolve the direct/transitive package closure against that one authorized immutable snapshot and architecture, recording resolver identity, version, configuration and exact resolution output.
- Download only the package artifacts in the resulting authorized closure when `.deb` acquisition is explicitly allowlisted; verify each filename, package metadata, architecture, byte length and SHA-256 against the authenticated index.
- Do not install, unpack, configure, execute, or otherwise activate any acquired package.

**C. Trust-material evidence and signature verification**
- Inspect and record the identity, source, version and full fingerprints of Debian archive trust material already present in an explicitly approved, trusted environment.
- Public Debian archive keyring/trust-material bytes MAY be retrieved for evidence only if the ERA explicitly allows retrieval. Retrieval does not make the key trusted.
- Verify repository signatures only with an already established, independently trusted Debian archive trust configuration whose identity and provenance are recorded in the ERA/evidence. If no such trust configuration is available, stop and request a separate trust-bootstrap decision.
- Importing a key, adding a key to a trust store, accepting a new fingerprint, changing trust policy, or deploying/rotating/revoking a trust anchor is NOT permitted under an ordinary evidence-acquisition ERA. These actions require a separate explicit Owner decision and a separately scoped trust-bootstrap procedure.
- Debian archive trust MUST remain separate from IANA OpenPGP source-archive trust under DG-O20/DG-O21 and DG-O07 runtime Ed25519 trust.

**D. Local evidence verification and packaging**
- Recompute hashes over retained evidence bytes; verify file sizes, package identities, manifest/index cross-references and evidence-bundle completeness.
- Produce deterministic inventory/lock records, verification logs, exceptions/gaps, and PASS/FAIL/NOT VERIFIED gate results.
- Preserve original retrieved bytes and failed/mismatched evidence. Do not silently replace a failed artifact with a later response or a different snapshot.

### 38.5 Explicitly prohibited operations

Unless a future, separately approved decision explicitly changes this boundary, an ERA under DG-O25 MUST NOT authorize:
- importing, accepting, trusting, deploying, rotating or revoking a new signing key, keyring, trust anchor, registry credential or signing identity;
- installing, unpacking, configuring, provisioning or activating OCI images or Debian packages;
- invoking a container engine to create or run a container, or executing commands inside an OCI image;
- installing or executing GCC, Binutils, Make, libc development packages, any compiler, linker, assembler, build system or `zic`;
- acquiring/building the IANA `tzcode2026f.tar.gz` or `tzdb-2026f.tar.lz` archives under this DG-O25 evidence run, or conducting Build A/Build B;
- selecting or changing exact build commands/flags, implementing acquisition automation, package resolver automation, build scripts, CI, generator, TZif parser, signature verifier, runtime loader, Trusted UTC provider or release automation;
- generating, signing, publishing, installing, activating or rolling back a timezone dataset;
- changing Broker Profile, Strategy Tester fixtures/baselines, EA source, strategy, parameters, risk controls, CSV/Manifest schema, or PR #8.

An operation not expressly listed in the ERA allowlist is prohibited. Convenience, tool defaults, transitive behavior, or a tool's automatic follow-up requests do not expand the allowlist.

### 38.6 Acquisition sequence and evidence custody

An authorized run MUST follow this sequence:

1. **Preflight:** confirm DG-O25 procedure approval, a complete unexpired ERA, exact scope, destination permissions, and that no excluded operation is required by the planned tool workflow.
2. **Trust precondition:** establish that the required Debian archive trust configuration is already approved and available. If not, stop before treating any signature as valid; request separate trust-bootstrap authorization.
3. **OCI acquisition:** retrieve only the authorized registry metadata/image bytes; preserve raw bytes and response metadata; verify OCI digests and platform descriptors; record the exact observed identities.
4. **Debian snapshot acquisition:** retrieve only authorized signed metadata and index files; preserve exact bytes and verify signature and Release-to-Packages checksums using the approved trust configuration.
5. **Dependency resolution:** resolve the complete closure against the single authorized immutable snapshot and target architecture. Record the solver, version, options, repository configuration, graph and deterministic lock.
6. **Package acquisition:** only if explicitly allowlisted, retrieve the exact `.deb` files in the resolved closure and verify their byte lengths and SHA-256 values against authenticated index entries. Do not install or unpack them.
7. **Reconciliation:** compare the actual direct pins to DG-O23 and the complete material input closure to DG-O22/DG-O24. Explain every additional package and non-package input. A mismatch is not silently normalized.
8. **Evidence sealing:** create the evidence index, hash every evidence file, retain exact source bytes/logs, record exceptions, and mark every applicable DG24 gate PASS, FAIL or NOT VERIFIED.
9. **Closeout:** stop all acquisition activity, revoke/close temporary access as applicable, record the final run state and exact evidence location, and submit the result for Owner review. Do not proceed to provisioning or build.

Evidence custody MUST preserve original bytes, acquisition timestamps, source URLs/references, tool identities, command/options, response metadata, verification outputs and hash relationships. Evidence bundles are immutable after sealing; corrections require a new revision with explicit supersession links.

### 38.7 Mandatory stop conditions

Immediately stop the affected activity, preserve available evidence, mark impacted gates NOT VERIFIED or FAIL as appropriate, and notify the Project Owner if any of the following occurs:

- ERA is missing, expired, revoked, incomplete, ambiguous, or its exact target differs from the observed request/response;
- registry/repository redirects to an unapproved host, source, repository, suite, component, architecture or snapshot;
- OCI tag/reference resolves to an unexpected digest, index/platform relationship, OS or architecture;
- required Debian snapshot is mutable, unavailable, incomplete, or cannot supply all approved direct pins and a coherent dependency closure;
- Debian signature cannot be validated using the already approved trust configuration, key status is uncertain, metadata is invalid, or a Packages checksum fails;
- any package name, version, architecture, filename, byte length or SHA-256 differs from authenticated metadata;
- dependency resolution requires another snapshot, testing/unstable/third-party repository, host package source, floating dependency, or unapproved fallback;
- a tool attempts to install/unpack/configure packages, run a container, execute a compiler/`zic`, or perform another prohibited operation;
- credentials, private keys, personal data, broker account data or unrelated host/user files appear in the evidence path or logs;
- evidence destination integrity, access control, immutable retention, or source-byte preservation cannot be established;
- the activity would require changing DG-O23 candidate pins, trust policy, architecture, ABI, toolchain input, or any other approved baseline.

Do not retry by silently changing source, key, snapshot, digest, package version, resolver option, or tool. Any proposed recovery or baseline change must be documented and returned to the Project Owner for a new decision/ERA.

### 38.8 Acceptance and closeout criteria

An evidence run is **ACQUISITION-COMPLETE** only when:
- its ERA was valid and followed without scope deviation;
- every retrieved artifact is tied to its exact source, identity, byte length and digest;
- all required signature and checksum checks were performed under the authorized trust precondition;
- direct and transitive package closure is complete for the authorized snapshot/architecture, or every unresolved gap is explicitly recorded;
- original bytes, metadata, logs, resolver record, package lock, toolchain inventory and evidence index are retained;
- every applicable DG24 gate has a PASS, FAIL or NOT VERIFIED result with supporting evidence;
- no prohibited provisioning, installation, container execution, compiler/`zic` execution, Build A/Build B, implementation or runtime/EA/strategy change occurred.

ACQUISITION-COMPLETE is an evidence-collection status only. It is not DG24-GATE-ACCEPTED, TOOLCHAIN-ACCEPTED, ZIC-BUILD-ACCEPTED, DATASET-GENERATOR-ACCEPTED, B1-ACCEPTED, or permission to provision/install/build. Gate acceptance and any later provisioning/build activity require their own review and explicit Owner decisions.

### 38.9 Explicit boundary

Approval of DG-O25, if granted, approves only the staged authorization procedure. It does NOT itself create an ERA or authorize any external access, key retrieval/import/trust, metadata or artifact download, package resolution, package acquisition, verification run, provisioning, installation, container execution, toolchain execution, `zic` build, Build A/Build B, implementation, dataset release, runtime integration, or EA/strategy changes.

Only a separate, explicit, complete Project Owner ERA may authorize the narrowly enumerated evidence-acquisition operations in Sections 38.3–38.4. That ERA cannot expand the prohibited operations in Section 38.5. Any trust-anchor bootstrap, provisioning, installation, container execution or build activity requires a distinct future decision and authorization.

### 38.10 Project Owner decision record

- **Decision ID:** DG-O25
- **Decision:** OWNER-APPROVED (2026-12-26).
- **Approved proposal:** adopt the complete staged evidence-execution authorization and acquisition procedure in Sections 38.1–38.9, including separate procedure approval and per-run Evidence Run Authorization (ERA), mandatory exact-scope allowlist, evidence custody, trust-domain separation, stop conditions, and explicit prohibition of provisioning/install/container/compiler/`zic`/Build A/Build B/implementation/runtime/EA/strategy activity.
- **Owner statement:** “Setuju seluruh rekomendasi DG-O25.”
- **Owner note:** “Tidak ada.”
- **Implementation boundary:** procedure approval only. No ERA is created by this decision record. No registry/repository access, trust-material retrieval/import/trust, metadata/artifact download, dependency resolution, package acquisition, verification execution, provisioning, installation, container/toolchain execution, `zic` build, Build A/Build B, implementation, dataset release, runtime integration, or EA/strategy changes are authorized. A separate, complete, explicit ERA remains mandatory before any evidence run.

## 40. Debian Trust Fingerprint Evidence Acquisition Authorization — DG-O26B

**Status:** OWNER-APPROVED — bounded public evidence acquisition only (2026-12-27). This authorization implements the evidence-retrieval stage required by DG-O26A. It does not establish trust or accept any fingerprint.

### 40.1 Purpose and linked decisions

DG-O26B is limited to collecting candidate public-key bytes and independently published identity/fingerprint/provenance records needed for Project Owner review under DG-O26A. It is scoped to the Debian 13 (Trixie) archive trust roles relevant to the approved Debian 13.8 candidate environment:
- Debian 13/Trixie archive automatic signing key;
- Debian 13/Trixie security archive automatic signing key;
- Debian 13/Trixie stable release key.

The exact role applicability and whether all three keys are required for the eventual selected repository scope remain subject to evidence review. Do not add Debian roles or releases by inference.

### 40.2 Exact allowlisted sources

Only the following HTTPS resources may be retrieved or inspected for this evidence run:

**A. Debian primary publication sources**
- `https://ftp-master.debian.org/keys.html` — official archive-key role/fingerprint index and signing-role description.
- `https://ftp-master.debian.org/keys/archive-key-13.asc` — public certificate bytes for the Trixie archive automatic signing key.
- `https://ftp-master.debian.org/keys/archive-key-13-security.asc` — public certificate bytes for the Trixie security archive automatic signing key.
- `https://ftp-master.debian.org/keys/release-13.asc` — public certificate bytes for the Trixie stable release key.
- `https://lists.debian.org/debian-devel-announce/2025/04/msg00001.html` — original Debian announcement for the Trixie archive keys, including the published key identities, fingerprints, signing subkeys and published SHA-256 values for the two archive automatic-key files.

**B. Third-party corroboration candidates — non-authoritative**
- `https://crates.io/crates/distro-keyring/0.3.0` — third-party package publication containing Debian keyring material/fingerprint records. Inspect package provenance and exact versioned artifact only to the extent necessary to compare key identity; do not treat package inclusion as Debian authority.
- `https://github.com/raspberrypi/pi-gen-micro` — third-party project publication containing a pinned Debian Trixie archive fingerprint. Inspect the repository's relevant source and revision metadata only; do not execute code or clone/build the project.

These sources are allowlisted for retrieval/inspection, not pre-certified as independent. The evidence report MUST assess administrative ownership, infrastructure, upstream feed and derivation. Debian-hosted pages and mailing lists are separate publication endpoints but remain within the Debian project trust domain; they MUST NOT be counted as two independent administrative trust channels. Third-party republication is corroboration only unless its provenance and independence are demonstrable. If two genuinely independent channels cannot be established, record the gate NOT VERIFIED and stop for Owner review; do not weaken DG-O26A.

### 40.3 Permitted operations

Only these operations are authorized:
1. Retrieve the exact allowlisted public certificate files and public text/metadata pages over HTTPS.
2. Record final URL, redirect chain, retrieval timestamp, HTTP status/headers where available, content type, byte length and SHA-256 for every retained byte artifact.
3. Parse public OpenPGP certificate data in an isolated, non-trusting inspection mode solely to enumerate primary and signing-subkey fingerprints, algorithms, creation/expiry data, user IDs, binding signatures and revocation information. No key may be imported into a user, system, global, ambient or project trust store.
4. Compare the observed fingerprints and role statements across the allowlisted records; document source independence, provenance, conflicts and gaps.
5. Preserve exact raw response bytes and produce a candidate evidence index and Owner-review report. Candidate evidence remains untrusted.

### 40.4 Explicit prohibitions

This authorization MUST NOT be used to:
- retrieve keys, fingerprints or content from any URL, host, keyserver, mirror, package repository, registry or source not listed in Section 40.2;
- follow redirects to an unlisted host; any redirect outside an allowlisted exact resource is a mandatory stop;
- retrieve Debian/OCI repository `InRelease`, `Release`, `Release.gpg`, `Packages`, package indexes, OCI manifests/layers, `.deb` files, Debian archive snapshots, or any toolchain/build artifacts;
- resolve package dependencies or acquire packages;
- import, accept, trust, certify, deploy, rotate or revoke any key; create or modify a keyring; modify GnuPG, Windows, OS, application or package-manager trust stores; or invoke ambient trust fallback;
- verify any Debian repository signature or claim that a repository or package is authenticated;
- install/unpack/configure packages, provision/run containers, execute compilers or `zic`, or run Build A/Build B;
- create acquisition automation, CI, generator/parser/verifier/loader/provider implementation, or make dataset/runtime/EA/strategy changes.

### 40.5 Evidence requirements and stop conditions

For each candidate key, the evidence package MUST record: role; exact primary fingerprint; every signing-subkey fingerprint and binding; public certificate filename/URL, byte length and SHA-256; algorithm and key size; creation, expiry and revocation status; user IDs; source timestamps; exact source URLs and revisions; retrieval metadata; and source-independence assessment. Preserve raw bytes unchanged. A source's published fingerprint or checksum is evidence to compare, not a trust anchor.

Stop immediately, preserve evidence and mark the affected item NOT VERIFIED if a redirect, unexpected host, missing artifact, fingerprint/subkey mismatch, role ambiguity, malformed certificate, unverifiable revocation state, unexplained checksum discrepancy, source dependence, inaccessible evidence custody, or unapproved operation is encountered. Do not substitute a source or key without a new Owner authorization.

### 40.6 Separate decisions — no implicit trust

DG-O26B authorizes evidence retrieval and inspection only. The following remain separate and unauthorized:
1. Project Owner acceptance of exact full fingerprint(s), signing-subkey binding, archive role, evidence revision and trust scope;
2. creation of a dedicated project-scoped verification keyring and import of only the explicitly accepted certificate(s);
3. repository signature-verification execution under a separate exact-scope authorization/ERA after the trust anchor has been established.

DG-O26B does not issue ERA-01 and does not authorize OCI/Debian repository access, metadata or package acquisition, dependency resolution, package acquisition, provisioning, installation, container/toolchain execution, `zic` build, Build A/Build B, implementation, dataset release, runtime integration, or EA/strategy changes.

### 40.7 Project Owner decision record

- **Decision ID:** DG-O26B
- **Decision:** **OWNER-APPROVED — bounded evidence acquisition only** (2026-12-27).
- **Approved scope:** Sections 40.1–40.6, including the exact allowlisted public sources, retrieval/inspection operations, evidence requirements, stop conditions and explicit prohibitions.
- **Owner statement:** “Baik setuju gunakan DG-O26B — Debian Trust Fingerprint Evidence Acquisition Authorization.”
- **Owner note:** Not provided.
- **Trust status after approval:** **TRUST NOT ESTABLISHED**. No fingerprint is accepted; no dedicated keyring is created; no Debian repository signature is authorized or verified.
- **Authorization boundary:** evidence acquisition only. No key import/trust, keyring creation, repository-signature verification, ERA-01, Debian/OCI repository metadata or package access, dependency resolution/acquisition, provisioning, installation, container/toolchain execution, `zic` build, Build A/Build B, implementation, dataset release, runtime integration, or EA/strategy changes.
### 40.8 Initial retrieval attempt — STOPPED / NOT VERIFIED — 2026-12-27

- **Authorized target attempted:** `https://ftp-master.debian.org/keys/archive-key-13.asc`.
- **Operation:** retrieve the exact allowlisted public certificate file only.
- **Result:** retrieval tool returned a download failure; no response body, HTTP status, redirect chain, or certificate bytes were made available to the evidence workspace.
- **Evidence retained:** none for this attempted binary artifact; no byte length or SHA-256 can be reported.
- **Disposition:** mandatory stop condition triggered (allowlisted artifact unavailable). Mark the attempted artifact NOT VERIFIED. Do not retry, use another URL, switch tool/source, or substitute a mirror under this authorization. Return to Project Owner for disposition or a new narrowly scoped authorization.
- **Trust effect:** none. No key was imported or accepted, no keyring was created, and no repository signature was verified. TRUST NOT ESTABLISHED remains unchanged.
### 40.9 DG-O26B-R1 — same-URL alternate retrieval authorization

- **Decision:** OWNER-APPROVED — narrowly scoped retry using an alternate retrieval method (2026-12-27).
- **Owner statement:** “Setuju DG-O26B-R1 — same URL, alternate retrieval method.”
- **Exact target:** `https://ftp-master.debian.org/keys/archive-key-13.asc` only.
- **Permitted method change:** use the web retrieval/open capability to request the exact same HTTPS URL, instead of the previously failed download method. The URL, host, path, intended certificate role and requested artifact remain unchanged.
- **Redirect rule:** do not follow a redirect to any host or URL other than the exact allowlisted target. If the tool cannot expose the returned certificate as preservable raw bytes with sufficient retrieval metadata, mark NOT VERIFIED and stop; do not infer or reconstruct bytes from rendered text.
- **Permitted output:** exact certificate response bytes, final URL/redirect record, timestamp, HTTP status/headers where available, content type, byte length and SHA-256, plus non-trusting local inspection of the public OpenPGP certificate as allowed by Section 40.3.
- **No scope expansion:** no other Trixie key URL, Debian page, third-party source, mirror, keyserver, repository metadata, OCI resource or package may be retrieved under DG-O26B-R1.
- **Prohibitions remain:** no key import/acceptance/trust, keyring creation or modification, trust-store modification, Debian repository signature verification, ERA-01, repository metadata/package access, dependency resolution/acquisition, provisioning, installation, container/toolchain execution, `zic` build, Build A/Build B, implementation, dataset release, runtime integration, or EA/strategy changes.
- **Trust effect:** none. The retry does not accept a fingerprint or establish Debian archive trust. Any subsequent trust-anchor acceptance remains a separate explicit Owner decision.
### 40.10 DG-O26B-R1 execution result — STOPPED / NOT VERIFIED — 2026-12-27

- **Exact target requested:** `https://ftp-master.debian.org/keys/archive-key-13.asc`.
- **Authorized alternate method attempted:** web retrieval/open capability against the exact same URL, as specified in Section 40.9.
- **Result:** the retrieval capability reported that the URL was not accessible. No certificate response body, HTTP status/headers, redirect chain, or raw certificate bytes were returned.
- **Evidence retained:** no certificate bytes; no byte length or SHA-256 can be computed. The retrieval error reference is `turn788356view0`.
- **Disposition:** DG-O26B-R1 exhausted. Mark the artifact **NOT VERIFIED** and stop. No third method, alternate URL, mirror, host, keyserver, or source has been attempted.
- **Trust effect:** none. No fingerprint is accepted; no key was imported; no keyring was created; no Debian repository signature was verified. **TRUST NOT ESTABLISHED** remains unchanged.
- **Next step:** Project Owner disposition is required before any further retrieval authorization or source/method change.
