Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$python = "C:\Python314\python.exe"
if (-not (Test-Path $python)) {
    $command = Get-Command python -ErrorAction Stop
    $python = $command.Source
}
& $python -m exorcan.collector --db "$PSScriptRoot\data\exorcan.sqlite3" --interval 15
