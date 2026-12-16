param(
    [string]$Python = "python"
)

$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $PSScriptRoot

Push-Location $projectRoot
try {
    & $Python -m pip install --upgrade pip
    if ($LASTEXITCODE -ne 0) { throw "Build step failed ($LASTEXITCODE)" }
    & $Python -m pip install -e ".[dev]"
    if ($LASTEXITCODE -ne 0) { throw "Build step failed ($LASTEXITCODE)" }
    & $Python -m skport_signin package onefile
    if ($LASTEXITCODE -ne 0) { throw "Build step failed ($LASTEXITCODE)" }
}
finally {
    Pop-Location
}

