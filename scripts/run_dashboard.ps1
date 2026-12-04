$ErrorActionPreference = "Stop"
if (-not (Test-Path ".\\BDSen\\Scripts\\streamlit.exe")) { throw "Streamlit not installed. Run scripts\\setup.ps1 first." }
& ".\\BDSen\\Scripts\\streamlit.exe" run dashboard/app.py
