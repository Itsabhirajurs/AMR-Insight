$ErrorActionPreference = "Stop"
Write-Host "=== AMR-Insight / BDSen setup ===" -ForegroundColor Cyan

python --version
if ($LASTEXITCODE -ne 0) { throw "Python is not available on PATH." }

java -version
if ($LASTEXITCODE -ne 0) { Write-Warning "Java was not found. Install/configure JDK 17 before running Spark." }

if (-not (Test-Path ".\BDSen\Scripts\python.exe")) {
    py -3.12 -m venv BDSen
}
Write-Host "Activating BDSen..."
& ".\BDSen\Scripts\Activate.ps1"
python -m pip install --upgrade pip
pip install -r requirements.txt
Write-Host "Setup complete. Activate later with: .\BDSen\Scripts\Activate.ps1" -ForegroundColor Green
