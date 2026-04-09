$ErrorActionPreference = "Stop"
$env:UV_LINK_MODE = "copy"

Set-Location "$PSScriptRoot\.."

Write-Host "Seeding datasets..."
npm run seed

Write-Host "Exporting training bundles..."
npm run export:training

Write-Host "Running evaluation reports..."
npm run evals

Write-Host "Running verification suite..."
npm run verify

Write-Host "Prove-or-kill pipeline complete."
