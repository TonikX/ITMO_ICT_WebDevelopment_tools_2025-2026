$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $scriptDir

$rootVenvPython = "..\..\..\..\..\.venv\Scripts\python.exe"
$localVenvPython = ".venv\Scripts\python.exe"

if (Test-Path $rootVenvPython) {
    $pythonExe = $rootVenvPython
    $depsMarker = "..\..\..\..\..\.venv\.deps_installed"
} else {
    if (-not (Test-Path $localVenvPython)) {
        Write-Host "Creating virtual environment..."
        python -m venv .venv
    }
    $pythonExe = $localVenvPython
    $depsMarker = ".venv\.deps_installed"
}

& $pythonExe -c "import uvicorn, jwt" *> $null
$needInstall = $LASTEXITCODE -ne 0

if ((-not (Test-Path $depsMarker)) -or $needInstall) {
    Write-Host "Installing dependencies (first run)..."
    & $pythonExe -m pip install -r "requirements.txt"
    New-Item -Path $depsMarker -ItemType File -Force | Out-Null
}

Write-Host "Starting FastAPI on http://127.0.0.1:8000"
& $pythonExe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
