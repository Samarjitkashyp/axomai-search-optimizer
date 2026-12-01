param(
    [switch]$Global
)

$ErrorActionPreference = "Stop"
$RepoUrl = "https://github.com/Samarjitkashyp/axomai-search-optimizer.git"
$TempDir = Join-Path $env:TEMP ("axomai-skill-" + [guid]::NewGuid().ToString("N"))

if ($Global) {
    $TargetBase = Join-Path $HOME ".gemini\config\skills"
} else {
    $TargetBase = Join-Path (Get-Location) ".agents\skills"
}

$DestDir = Join-Path $TargetBase "axomai-search-optimizer"

Write-Host "Installing AxomAI Search Optimizer to $DestDir..." -ForegroundColor Cyan
git clone --depth 1 $RepoUrl $TempDir | Out-Null

New-Item -ItemType Directory -Force -Path $TargetBase | Out-Null
if (Test-Path $DestDir) {
    Remove-Item -Recurse -Force $DestDir
}
Copy-Item -Recurse (Join-Path $TempDir "axomai-search-optimizer") $DestDir
Remove-Item -Recurse -Force $TempDir

Write-Host "Installed successfully at $DestDir" -ForegroundColor Green
