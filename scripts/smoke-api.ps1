$ErrorActionPreference = "Stop"

$baseUrl = if ($args.Length -gt 0) { $args[0] } else { "http://127.0.0.1:8000" }

Write-Host "Checking API health at $baseUrl"
$health = Invoke-RestMethod -Uri "$baseUrl/health" -Method Get
$overview = Invoke-RestMethod -Uri "$baseUrl/overview" -Method Get

Write-Host "Health: $($health.status)"
Write-Host "Dataset: $($overview.dataset.id)"
Write-Host "Orbit families: $($overview.orbit_classes.Count)"
Write-Host "Recent runs: $($overview.recent_runs.Count)"

