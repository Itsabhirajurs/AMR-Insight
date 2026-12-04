
import os
import sys
from pathlib import Path

# Use the active BDSen Python interpreter
os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

from pyspark.sql import SparkSession
from pyspark.sql import functions as F


INPUT_FILE = "data/processed/amr_records.parquet"
REPORT_FILE = "reports/outputs/spark_sql_summary.txt"


def main():

    if not Path(INPUT_FILE).exists():
        raise FileNotFoundError(INPUT_FILE)

    spark = (
        SparkSession.builder
        .appName("AMR-Insight-Spark-SQL")
        .master("local[2]")
        .config("spark.driver.memory", "4g")
        .config("spark.sql.shuffle.partitions", "4")
        .config("spark.pyspark.python", sys.executable)
        .config("spark.pyspark.driver.python", sys.executable)
        .getOrCreate()
    )

    spark.sparkContext.setLogLevel("WARN")

    try:

        print("\n" + "=" * 60)
        print("AMR-INSIGHT: SPARK SQL ANALYSIS")
        print("=" * 60)

        # 1. Read the processed Parquet file
        df = spark.read.parquet(INPUT_FILE)

        # 2. Exclude exact duplicate records
        df = df.dropDuplicates()

        # 3. Prepare SQL view
        df.createOrReplaceTempView("amr_records")

        print(f"\nRecords available: {df.count():,}")

        # SQL report helper
        report = [
            "AMR-INSIGHT SPARK SQL ANALYSIS",
            "=" * 55,
            f"Input: {INPUT_FILE}",
            f"Analyzed records: {df.count():,}",
            ""
        ]

        def run_query(title, query):

            print("\n" + "=" * 55)
            print(title)
            print("=" * 55)

            result = spark.sql(query)

            result.show(15, truncate=False)

            rows = result.collect()

            report.append("\n" + title)
            report.append("-" * 45)

            for row in rows:
                report.append(
                    " | ".join(
                        str(value) if value is not None else "NULL"
                        for value in row
                    )
                )

        # ------------------------------------------------
        # QUERY 1: DATASET SUMMARY
        # ------------------------------------------------

        run_query(
            "1. OVERALL DATASET SUMMARY",

            """
            SELECT
                COUNT(*) AS total_records,
                COUNT(DISTINCT biosample_acc) AS unique_biosamples,
                COUNT(DISTINCT scientific_name) AS species,
                COUNT(DISTINCT element_symbol) AS genes,
                COUNT(DISTINCT class) AS amr_classes
            FROM amr_records
            """
        )

        # ------------------------------------------------
        # QUERY 2: TOP AMR GENES
        # ------------------------------------------------

        run_query(
            "2. TOP 15 AMR GENES",

            """
            SELECT
                element_symbol,
                COUNT(*) AS detection_records,
                COUNT(DISTINCT biosample_acc) AS unique_biosamples
            FROM amr_records
            WHERE element_symbol IS NOT NULL
            GROUP BY element_symbol
            ORDER BY detection_records DESC
            LIMIT 15
            """
        )

        # ------------------------------------------------
        # QUERY 3: BACTERIAL SPECIES
        # ------------------------------------------------

        run_query(
            "3. TOP 15 BACTERIAL SPECIES",

            """
            SELECT
                scientific_name,
                COUNT(*) AS detection_records,
                COUNT(DISTINCT biosample_acc) AS unique_biosamples
            FROM amr_records
            GROUP BY scientific_name
            ORDER BY detection_records DESC
            LIMIT 15
            """
        )

        # ------------------------------------------------
        # QUERY 4: ANTIMICROBIAL CLASS
        # ------------------------------------------------

        run_query(
            "4. ANTIMICROBIAL CLASS DISTRIBUTION",

            """
            SELECT
                class,
                COUNT(*) AS detection_records,
                COUNT(DISTINCT biosample_acc) AS unique_biosamples
            FROM amr_records
            GROUP BY class
            ORDER BY detection_records DESC
            """
        )

        # ------------------------------------------------
        # QUERY 5: GEOGRAPHICAL DISTRIBUTION
        # ------------------------------------------------

        run_query(
            "5. TOP 15 REPORTED LOCATIONS",

            """
            SELECT
                geo_loc_name,
                COUNT(*) AS detection_records,
                COUNT(DISTINCT biosample_acc) AS unique_biosamples
            FROM amr_records
            WHERE geo_loc_name IS NOT NULL
            GROUP BY geo_loc_name
            ORDER BY detection_records DESC
            LIMIT 15
            """
        )

        # ------------------------------------------------
        # QUERY 6: YEAR-WISE DISTRIBUTION
        # ------------------------------------------------

        run_query(
            "6. COLLECTION YEAR DISTRIBUTION",

            """
            SELECT
                collection_year,
                COUNT(*) AS detection_records,
                COUNT(DISTINCT biosample_acc) AS unique_biosamples
            FROM amr_records
            WHERE collection_year IS NOT NULL
              AND collection_year BETWEEN 1900 AND 2100
            GROUP BY collection_year
            ORDER BY collection_year
            """
        )

        # ------------------------------------------------
        # SAVE REPORT
        # ------------------------------------------------

        Path(REPORT_FILE).parent.mkdir(
            parents=True,
            exist_ok=True
        )

        Path(REPORT_FILE).write_text(
            "\n".join(report),
            encoding="utf-8"
        )

        print("\n" + "=" * 60)
        print("SPARK SQL ANALYSIS COMPLETED")
        print("=" * 60)

        print(f"Report saved: {REPORT_FILE}")

    finally:

        spark.stop()


if __name__ == "__main__":
    main()
