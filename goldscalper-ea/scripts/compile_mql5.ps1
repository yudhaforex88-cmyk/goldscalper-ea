param(
  [string]$MetaEditor = $env:METAEDITOR64,
  [string]$TerminalDataPath = ""
)
$ErrorActionPreference = "Stop"
if ([string]::IsNullOrWhiteSpace($MetaEditor) -or -not (Test-Path $MetaEditor)) {
  throw "Set METAEDITOR64 to the full path of MetaEditor64.exe."
}
$repoRoot = Split-Path -Parent $PSScriptRoot
$source = Join-Path $repoRoot "src\MQL5\Experts\GoldScalper\GoldScalper.mq5"
$log = Join-Path $repoRoot "build-metaeditor.log"
if (-not (Test-Path $source)) { throw "EA source not found: $source" }
$args = @("/compile:$source", "/log:$log")
if (-not [string]::IsNullOrWhiteSpace($TerminalDataPath)) {
  $args += "/datapath:$TerminalDataPath"
}
& $MetaEditor @args
if (-not (Test-Path $log)) { throw "MetaEditor did not create a compile log." }
$compileLog = Get-Content $log -Raw
if ($compileLog -notmatch "0 errors") {
  Write-Output $compileLog
  throw "MetaEditor compile failed or reported errors. Inspect $log"
}
Write-Output $compileLog
if ($compileLog -notmatch "0 warnings") {
  throw "MetaEditor reported warnings. Inspect $log"
}
Write-Output "GoldScalper B0 compile passed."
