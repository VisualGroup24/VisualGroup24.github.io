param(
    [switch]$Crawl
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
$python = Join-Path $root ".venv\Scripts\python.exe"

if (-not (Test-Path $python)) {
    throw "Python environment missing. Run scripts\setup.ps1 first."
}

& $python -m pipeline.build --stage official
if ($Crawl) {
    & $python -m pipeline.build --stage crawl
}
& $python -m pipeline.build --stage analytics
& $python -m pipeline.build --stage build

# Estate coordinates are not a pipeline output: they are recovered from the
# (git-ignored) crawl cache by scripts\extract-estate-coords.py. Carry the
# committed file across so the app copy survives a data rebuild.
$coords = Join-Path $root "data\processed\latest\estate-coords.json"
if (Test-Path $coords) {
    Copy-Item $coords (Join-Path $root "app\public\data\latest\estate-coords.json") -Force
}
$walk = Join-Path $root "data\processed\latest\mtr-walk.json"
if (Test-Path $walk) {
    Copy-Item $walk (Join-Path $root "app\public\data\latest\mtr-walk.json") -Force
}
else {
    Write-Host "Note: no estate-coords.json yet. Run scripts\extract-estate-coords.py to build it."
}

Write-Host "Done. App data is in app\public\data\latest\"
