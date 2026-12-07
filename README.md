# AMR-Insight

**Big Data Analytics for Antimicrobial Resistance (AMR) Gene Surveillance**  
M.Sc. Data Science — Big Data Systems Project

AMR-Insight analyses AMR gene-detection records from NCBI MicroBIGG-E. The project demonstrates a reproducible data pipeline using PySpark, Spark RDD operations, Spark SQL, Parquet, HDFS, Apache Hive and an interactive Streamlit dashboard.

## Project results

| Measure | Result |
|---|---:|
| AMR detection records in the selected extract | 135,000 |
| Unique BioSamples | 32,425 |
| Unique target accessions | 32,429 |
| Bacterial species | 433 |
| AMR gene symbols | 701 |
| AMR classes | 30 |
| Exact duplicate rows identified | 64 |
| Processed Parquet size | 4.56 MB |

The selected 135,000 records were taken in `target_data_id` order. They are not a random or globally representative sample. A detection record is not equivalent to a unique bacterial isolate or a phenotypic antimicrobial-susceptibility result. Do not interpret the counts as global AMR prevalence.

## Technology stack

| Component | Use in this project |
|---|---|
| Python 3.12.6 | Project scripts and dashboard |
| Apache Spark / PySpark 3.5.9 | DataFrame cleaning, transformations and analysis |
| Spark RDD | MapReduce-style aggregation using key-value transformations |
| Spark SQL | Structured analytical queries |
| PyArrow / Parquet | Processed columnar storage |
| Apache Hadoop 3.5.0 | HDFS storage service in Docker |
| Apache Hive 4.2.1 | External Parquet table, SQL analytics and year partitioning |
| Streamlit and Plotly | Interactive dashboard and visualisations |
| Java 17 | Runtime for Spark/Hadoop tooling |

**Execution note:** Spark was run locally (`local[2]`). HDFS was demonstrated with one NameNode and one DataNode. Hive queries used the local MapReduce execution mode in the single-container setup; this is not a multi-node YARN/Tez cluster.

## Repository structure

```text
AMR-Insight/
├── config/
├── dashboard/
│   └── app.py
├── data/
│   ├── raw/
│   ├── interim/
│   └── processed/
├── hdfs/
│   └── compose.yaml
├── hive/
│   ├── compose.yaml
│   ├── conf/
│   └── sql/
├── reports/
│   ├── final/
│   └── outputs/
├── scripts/
├── src/
│   └── preprocessing/
├── tests/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Dataset

**Source:** NCBI Pathogen Detection — MicroBIGG-E  
https://www.ncbi.nlm.nih.gov/pathogens/microbigge/

The project extract is filtered to AMR records (`subtype = 'AMR'`) and contains 135,000 rows. Place the downloaded source file at:

```text
data/raw/microbigge_amr_135k.csv
```

The raw and processed datasets are excluded from Git because they are data artefacts, not source code. Recreate them by following the processing steps below. The report documents the selected extract and its limitations.

## Environment setup (Windows PowerShell)

Prerequisites: Python 3.12, Java 17 and Git. Docker Desktop is required for the HDFS/Hive components.

```powershell
py -3.12 -m venv BDSen
.\BDSen\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python --version
java -version
```

If PowerShell blocks virtual-environment activation in the current terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\BDSen\Scripts\Activate.ps1
```

Set `JAVA_HOME` to the actual Java 17 installation directory if it is not already configured.

## Run the Spark processing and analytics

Run from the project root after placing the CSV in `data/raw/`:

```powershell
python -m src.preprocessing.process_amr_data
python -m src.preprocessing.rdd_amr_analysis
python -m src.preprocessing.spark_sql_analysis
```

Expected outputs:

- `data/processed/amr_records.parquet`
- `reports/outputs/data_quality_summary.txt`
- `reports/outputs/rdd_mapreduce_summary.txt`
- `reports/outputs/spark_sql_summary.txt`

The RDD analysis excludes 64 exact duplicate rows and operates on 134,936 unique records. The source DataFrame/SQL summaries retain the 135,000 source rows unless a query explicitly deduplicates them.

## HDFS setup and upload

Start the HDFS services:

```powershell
docker compose -f .\hdfs\compose.yaml up -d
docker compose -f .\hdfs\compose.yaml ps
```

The NameNode web interface is available at `http://localhost:9870`.

Create the destination and upload the processed Parquet file:

```powershell
docker exec amr-namenode hdfs dfs -mkdir -p /amr-insight/processed
docker cp .\data\processed\amr_records.parquet amr-namenode:/tmp/amr_records.parquet
docker exec amr-namenode hdfs dfs -put -f /tmp/amr_records.parquet /amr-insight/processed/
docker exec amr-namenode hdfs dfs -ls -h /amr-insight/processed
```

Do not format an already initialised NameNode or remove Docker volumes containing HDFS data unless intentionally resetting the environment.

## Hive setup and SQL

Start HiveServer2 after HDFS is available:

```powershell
docker compose -f .\hive\compose.yaml up -d
docker compose -f .\hive\compose.yaml ps
```

HiveServer2 JDBC port: `10000`; web UI: `http://localhost:10002`.

Connect with Beeline:

```powershell
docker exec -it amr-hiveserver2 beeline -u "jdbc:hive2://localhost:10000/default"
```

Select the project database before querying the tables:

```sql
USE amr_insight;
SHOW TABLES;
DESCRIBE amr_records;
SELECT COUNT(*) FROM amr_records;
```

Run the SQL scripts from the container after copying them into the Hive container, or execute their statements in Beeline:

- `hive/sql/01_create_amr_table.sql`
- `hive/sql/02_hive_analytics.sql`
- `hive/sql/03_partition_amr_data.sql`

The external table contains 135,000 records. The year-partitioned table also contains 135,000 records, registered across 65 partitions, including a default partition for 6,815 records with missing collection year. The 2022 partition contains 41,414 records. `EXPLAIN DEPENDENCY` confirmed that a query filtered to 2022 selected the `collection_year=2022` partition.

In the local Hive container, the session used these settings to run queries without YARN/Tez:

```sql
SET hive.execution.engine=mr;
SET mapreduce.framework.name=local;
SET mapred.job.tracker=local;
SET hive.exec.mode.local.auto=true;
```

## Launch the dashboard

After the processed Parquet file has been generated:

```powershell
streamlit run .\dashboard\app.py
```

Open `http://localhost:8501`.

The dashboard includes:

- Overview: dataset KPIs, top genes, AMR classes, species, reported locations and collection-year profile.
- Pattern Lab: species/class heatmap and gene co-occurrence analysis.
- Timeline: animated yearly AMR-class comparison.
- Gene Spotlight: gene-specific sample, species and reference identity/coverage views.
- Record Explorer: searchable records and CSV export.
- Data Quality: missingness and methodology summary.

The dashboard reads the local processed Parquet file. HDFS and Hive are implemented as separate storage and query components; the dashboard does not directly query Hive or HDFS.

## Final project report

The final report is stored in `reports/final/` in the submitted project copy:

- `AMR_Insight_Project_Report_Final.pdf`
- `AMR_Insight_Project_Report_Final.docx`

## Important interpretation and limitations

- The extract is identifier-ordered, not random or globally representative.
- Detection-record counts are not isolate-level prevalence estimates.
- Missing/withheld location values must not be treated as geographic observations.
- Collection-year counts describe this extract and do not establish global temporal trends.
- Local Spark execution and a single-DataNode HDFS setup demonstrate the technologies but do not establish multi-node scaling performance.
- Hive used local MapReduce execution in this environment rather than a configured YARN/Tez cluster.

## Security and version control

- Keep credentials and local secrets in `.env`; never commit `.env`.
- Use `.env.example` only for non-secret configuration examples.
- Do not commit `BDSen/`, `__pycache__/`, raw CSV exports or processed Parquet data.
- Commit source code, configuration, SQL scripts, summary outputs, report documents and presentation files.

## Project repository

https://github.com/Itsabhirajurs/AMR-Insight
