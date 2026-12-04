$ErrorActionPreference = "Stop"
if (-not (Test-Path ".\\BDSen\\Scripts\\python.exe")) { throw "BDSen environment not found. Run scripts\\setup.ps1 first." }
& ".\\BDSen\\Scripts\\python.exe" main.py
