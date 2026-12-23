# MT5--Local Repository--GitHub Integration Verification

**Document ID:** EVIDENCE-MT5-INTEGRATION-2026-12-23\
**Project:** GoldScalper EA\
**Verification date:** 2026-12-23\
**Repository:** `yudhaforex88-cmyk/goldscalper-ea`\
**Branch:** `build/g22-scaled-param-hash`\
**Status:** PASS --- verified for the checks documented below

------------------------------------------------------------------------

## 1. Purpose

This document records the verification of the GoldScalper EA source-code
integration between:

1.  GitHub remote repository;
2.  the local Git working repository; and
3.  the MetaTrader 5 (EXNESS) data directory.

The objective is to establish evidence that the MT5 source directories
resolve to the intended local repository and that selected source files
are byte-for-byte identical at both paths.

## 2. Environment and locations

  -----------------------------------------------------------------------------------------------------------
  Item                                Verified value
  ----------------------------------- -----------------------------------------------------------------------
  Local repository root               `G:\fx\GoldScalper\goldscalper-ea`

  Project source directory            `G:\fx\GoldScalper\goldscalper-ea\goldscalper-ea`

  Git branch                          `build/g22-scaled-param-hash`

  Remote tracking branch              `origin/build/g22-scaled-param-hash`

  MT5 terminal data directory         `%APPDATA%\MetaQuotes\Terminal\53785E099C927DB68A545C249CDBCE06`

  MT5 MQL5 directory                  `%APPDATA%\MetaQuotes\Terminal\53785E099C927DB68A545C249CDBCE06\MQL5`
  -----------------------------------------------------------------------------------------------------------

The terminal ID above was identified from the user's local terminal
directory listing. The user should retain this document with the
corresponding terminal installation evidence.

## 3. Git repository verification

The following commands were executed from:

`G:\fx\GoldScalper\goldscalper-ea`

``` powershell
git rev-parse --show-toplevel
git branch --show-current
git status
```

Observed results:

``` text
G:/fx/GoldScalper/goldscalper-ea
build/g22-scaled-param-hash
On branch build/g22-scaled-param-hash
Your branch is up to date with 'origin/build/g22-scaled-param-hash'.

nothing to commit, working tree clean
```

### 3.1 Commit parity

Commands:

``` powershell
git rev-parse HEAD
git rev-parse origin/build/g22-scaled-param-hash
```

Observed local and remote commit:

``` text
b9f89cbe4e120ed713feeabd9cfa6804e00cad4e3e16adc29cfaf526ef127bcf
```

**Result: PASS.** The local `HEAD` and the locally recorded
remote-tracking reference resolved to the same commit. The working tree
was clean at the time of inspection.

Note: this confirms parity with the local `origin/...` remote-tracking
reference at the time of the command. It does not independently prove
that GitHub had no newer commit unless a fresh `git fetch origin` was
performed immediately beforehand.

## 4. Symbolic-link verification

The following three MT5 directories were inspected using PowerShell
`Get-Item` with `-Force`.

  -----------------------------------------------------------------------------------------------
  MT5 destination                 Link type               Target
  ------------------------------- ----------------------- ---------------------------------------
  `MQL5\Experts\GoldScalper`      SymbolicLink            `...\src\MQL5\Experts\GoldScalper`

  `MQL5\Indicators\GoldScalper`   SymbolicLink            `...\src\MQL5\Indicators\GoldScalper`

  `MQL5\Include\GoldScalper`      SymbolicLink            `...\src\MQL5\Include\GoldScalper`
  -----------------------------------------------------------------------------------------------

Full repository target root:

`G:\fx\GoldScalper\goldscalper-ea\goldscalper-ea\src\MQL5`

Full MT5 data root:

`C:\Users\Kupan\AppData\Roaming\MetaQuotes\Terminal\53785E099C927DB68A545C249CDBCE06\MQL5`

Observed attributes for all three destination directories included:

``` text
Attributes : Directory, ReparsePoint
LinkType   : SymbolicLink
```

**Result: PASS.** All three MT5 directories were confirmed as symbolic
links to the intended repository source directories.

## 5. SHA256 file parity

SHA256 hashes were calculated for selected files at both the repository
source path and the MT5 path using `Get-FileHash -Algorithm SHA256`.

  -------------------------------------------------------------------------------------------------------------------------------------------------
  File                                                 SHA256                                                               Match
  ---------------------------------------------------- -------------------------------------------------------------------- -----------------------
  `Experts\GoldScalper\GoldScalper.mq5`                `2693A3C65B60B9D2E7A1F852D9ACFAD3B623744AD4FB4E15C3550AA112A73BA2`   TRUE

  `Indicators\GoldScalper\PivotFractal.mq5`            `227FDDA2B1E9C6BFA6031EEB8BD4C7204950DEC44E0E2DCBB6C989BC67365ADE`   TRUE

  `Include\GoldScalper\Config\Inputs.mqh`              `B6E206A51A634F37A7215FB2A867FB696E30090DDA8FB21AB670538C63FC19AF`   TRUE

  `Include\GoldScalper\Config\ParamHashContract.mqh`   `4B28AAE3184E82D1A92325E34215EA4B12ADE88415DAB9696344C23F0F9F34CD`   TRUE

  `Include\GoldScalper\Core\Types.mqh`                 `71EC1130815AE79DE885D1500C271767719DB73F7A1192DC1BE90B6647FCCFB1`   TRUE
  -------------------------------------------------------------------------------------------------------------------------------------------------

**Result: PASS --- 5/5 selected files matched.**

The matching SHA256 values establish byte-for-byte equality for these
five files at the time of testing. This is a sample verification, not a
complete hash inventory of every file in `src\MQL5`.

## 6. MetaEditor compile verification

The user reported that `GoldScalper.mq5` was compiled successfully in
MetaEditor after the symbolic-link integration.

**Result: PASS --- compile reported successful by the user.**

The exact compile log, timestamp, MetaEditor build number, error count,
and warning count were not included in the evidence supplied for this
document. Therefore, this record does not independently certify
`0 errors / 0 warnings`; attach the MetaEditor compile log or screenshot
if that level of evidence is required.

## 7. Overall verification matrix

  ---------------------------------------------------------------------------------
  Verification item       Result                  Evidence basis
  ----------------------- ----------------------- ---------------------------------
  Local Git repository    PASS                    `git rev-parse --show-toplevel`
  root                                            

  Active branch           PASS                    `git branch --show-current`

  Working tree clean      PASS                    `git status`

  Local/remote-tracking   PASS                    `git rev-parse HEAD` and
  commit parity                                   `origin/...`

  Experts symbolic link   PASS                    `Get-Item`, `LinkType`, `Target`

  Indicators symbolic     PASS                    `Get-Item`, `LinkType`, `Target`
  link                                            

  Include symbolic link   PASS                    `Get-Item`, `LinkType`, `Target`

  Selected source-file    PASS                    5 of 5 hashes matched
  SHA256 parity                                   

  MetaEditor compile      PASS (user-reported)    User confirmation; raw compile
                                                  log not attached
  ---------------------------------------------------------------------------------

## 8. Conclusion

The evidence supplied on 2026-12-23 supports the following conclusion:

**The GoldScalper local repository is connected to the identified MT5
EXNESS data directory through three verified symbolic links. Five
selected MQL5 source files are byte-for-byte identical between the
repository and MT5 paths. The local Git commit matches the local
remote-tracking reference for `build/g22-scaled-param-hash`, and the
working tree was clean. The user also reported a successful MetaEditor
compile.**

Accordingly, the Git--local repository--MT5 filesystem integration is
**PASS for the scope of checks recorded in this document**.

This conclusion does not certify: - parity of every file in the
repository or MT5 data directory; - a fresh live fetch against GitHub at
the exact verification time; - runtime behavior, Strategy Tester
results, trading performance, or execution safety; - runtime parity or
parameter-hash parity beyond previously documented independent test
evidence; - the exact compile error/warning counts without the raw
MetaEditor compile log.

## 9. Recommended follow-up evidence

For a stronger, reproducible audit package, retain:

1.  the output of `git fetch origin` followed by local/remote commit
    comparison;
2.  a full SHA256 manifest for all tracked files under `src\MQL5`;
3.  the MetaEditor compile log showing the file path, build, timestamp,
    errors, and warnings;
4.  the output of a symbolic-link validation script showing all three
    link targets;
5.  the commit SHA and this evidence document together in the same audit
    record.

## 10. Reproduction commands

Run from the local repository root:

``` powershell
git fetch origin
git rev-parse HEAD
git rev-parse origin/build/g22-scaled-param-hash
git status
```

Inspect the three links:

``` powershell
$DataPath = "$env:APPDATA\MetaQuotes\Terminal\53785E099C927DB68A545C249CDBCE06"

$Targets = @(
    "$DataPath\MQL5\Experts\GoldScalper",
    "$DataPath\MQL5\Indicators\GoldScalper",
    "$DataPath\MQL5\Include\GoldScalper"
)

foreach ($Path in $Targets) {
    Get-Item $Path -Force |
        Format-List FullName,Attributes,LinkType,Target
}
```

------------------------------------------------------------------------

**Document control:** This is an evidence record based on command output
and user-reported compile success supplied in the conversation on
2026-12-23. It should be committed to the repository only after the
project owner reviews and accepts the record.
