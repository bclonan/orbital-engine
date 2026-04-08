$ErrorActionPreference = "Stop"

Set-Location "$PSScriptRoot\.."

Write-Host "Syncing Python workspace..."
uv sync --project apps/api --extra dev

Write-Host "Installing web dependencies..."
npm install

Write-Host "Bootstrap complete."

