# AMR-Insight
Big Data Analytics for Antimicrobial Resistance (AMR) Gene Surveillance.

## Stack
- Python 3.12
- Java 17
- PySpark 3.5.5 (local execution initially)
- Parquet / PyArrow
- Spark SQL
- Streamlit + Plotly
- Optional Docker-based Hadoop/HDFS integration (added after the local pipeline is validated)

## 1. Prerequisites
Install:
- Python 3.12.x
- Java JDK 17 (set `JAVA_HOME`)
- Git
- Docker Desktop (optional for the first local Spark milestone)
- Antigravity IDE

Check:
```powershell
python --version
java -version
git --version
docker version
```

## 2. Create the BDSen environment
Open this project folder in Antigravity, open its PowerShell terminal, then run:
```powershell
py -3.12 -m venv BDSen
.\BDSen\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```
If PowerShell blocks activation for this terminal, use:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\BDSen\Scripts\Activate.ps1
```

## 3. Configure Java
Set `JAVA_HOME` to your JDK 17 installation. Example (adjust if your installation path differs):
```powershell
$env:JAVA_HOME = "C:\Program Files\Java\jdk-17"
$env:Path = "$env:JAVA_HOME\bin;$env:Path"
java -version
```
Do not blindly use the example path if your JDK is installed elsewhere.

## 4. Verify Spark
```powershell
python -c "import pyspark; print('PySpark', pyspark.__version__)"
python -c "from pyspark.sql import SparkSession; s=SparkSession.builder.master('local[2]').appName('AMR-Insight-check').getOrCreate(); print(s.range(5).count()); s.stop()"
```

## 5. Dataset placement
Keep the original downloaded NCBI MicroBIGG-E CSV/TSV unchanged in:
`data/raw/`

Do not rename columns or manually edit the original. Once the download is complete, we will inspect its real schema and adapt the ingestion/cleaning code to the actual export.

## 6. Run the project
```powershell
python main.py
streamlit run dashboard/app.py
```

## 7. Project principles
- Distinguish gene detection from phenotypic antimicrobial susceptibility.
- Report raw rows, unique isolate IDs, unique genes, and missingness separately.
- Preserve source files; write derived outputs to `data/interim/` and `data/processed/`.
- Do not commit large raw datasets, API keys, or credentials.
- Record dataset source, download date, filters, and data dictionary in the final report.
