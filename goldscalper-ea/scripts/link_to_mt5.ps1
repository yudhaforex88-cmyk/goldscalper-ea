# Hubungkan src/MQL5 ke folder data terminal MT5 dengan symlink (jalankan sebagai Administrator).
param([Parameter(Mandatory=$true)][string]$DataPath)
$repo = Split-Path -Parent $PSScriptRoot
$pairs = @(
  @{ Src = "$repo\src\MQL5\Experts\GoldScalper";    Dst = "$DataPath\MQL5\Experts\GoldScalper" },
  @{ Src = "$repo\src\MQL5\Indicators\GoldScalper"; Dst = "$DataPath\MQL5\Indicators\GoldScalper" },
  @{ Src = "$repo\src\MQL5\Include\GoldScalper";    Dst = "$DataPath\MQL5\Include\GoldScalper" }
)
foreach ($p in $pairs) {
  if (Test-Path $p.Dst) { Write-Host "Sudah ada: $($p.Dst)"; continue }
  New-Item -ItemType SymbolicLink -Path $p.Dst -Target $p.Src | Out-Null
  Write-Host "Terhubung: $($p.Dst)"
}
