$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
if (-not (Test-Path ".\data")) { New-Item -ItemType Directory -Path ".\data" | Out-Null }
& python .\server.py
