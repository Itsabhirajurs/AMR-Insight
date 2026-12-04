from pathlib import Path

import setuptools  # Python 3.12 compatibility for PySpark

import pyarrow.parquet as pq

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

# ============================================================
# CONFIGURATION
# ============================================================

INPUT_FILE = "data/raw/microbigge_amr_135k.csv"

OUTPUT_FILE = "data/processed/amr_records.parquet"

REPORT_FILE = "reports/outputs/data_quality_summary.txt"

MISSING_VALUES = ["", "null", "none", "na", "n/a"]

NUMERIC_COLUMNS = [
    "pct_ref_coverage",
    "pct_ref_identity"
]

METADATA_COLUMNS = [
    "biosample_acc",
    "protein_acc",
    "geo_loc_name",
    "isolation_source",
    "epi_type",
    "host",
    "strain",
    "serovar",
    "collection_date"
]


# ============================================================
# MAIN PIPELINE
# ============================================================

def main():

    if not Path(INPUT_FILE).exists():
        raise FileNotFoundError(
            f"Dataset not found: {INPUT_FILE}"
        )

    spark = (
        SparkSession.builder
        .appName("AMR-Insight-Processing")
        .master("local[2]")
        .config("spark.driver.memory", "4g")
        .config("spark.sql.shuffle.partitions", "4")
        .config("spark.sql.adaptive.enabled", "true")
        .getOrCreate()
    )

    spark.sparkContext.setLogLevel("WARN")

    try:

        print("\n" + "=" * 60)
        print("AMR-INSIGHT: PYSPARK DATA PROCESSING")
        print("=" * 60)

        # ----------------------------------------------------
        # STEP 1: DATA INGESTION
        # ----------------------------------------------------

        df = (
            spark.read
            .option("header", True)
            .option("inferSchema", False)
            .option("mode", "PERMISSIVE")
            .option("quote", '"')
            .option("escape", '"')
            .csv(INPUT_FILE)
        )

        print("\nSTEP 1: DATA INGESTION")
        df.printSchema()

        # ----------------------------------------------------
        # STEP 2: DATA CLEANING
        # ----------------------------------------------------

        clean_expressions = []

        for column in df.columns:

            value = F.trim(F.col(column))

            clean_value = F.when(
                value.isNull()
                | F.lower(value).isin(*MISSING_VALUES),
                F.lit(None).cast("string")
            ).otherwise(value)

            clean_expressions.append(
                clean_value.alias(column)
            )

        df = df.select(*clean_expressions)

        # Convert numeric fields
        for column in NUMERIC_COLUMNS:

            df = df.withColumn(
                column,
                F.col(column).cast("double")
            )

        # Extract collection year
        df = df.withColumn(
            "collection_year",
            F.regexp_extract(
                F.col("collection_date"),
                r"(\d{4})",
                1
            ).cast("int")
        )

        # Cache cleaned data for repeated analytics
        df.cache()

        print("\nSTEP 2: DATA CLEANING COMPLETED")

        # ----------------------------------------------------
        # STEP 3: DATASET STATISTICS
        # ----------------------------------------------------

        metrics = df.agg(

            F.count("*").alias("total_records"),

            F.countDistinct("biosample_acc")
            .alias("unique_biosamples"),

            F.countDistinct("target_acc")
            .alias("unique_targets"),

            F.countDistinct("scientific_name")
            .alias("unique_species"),

            F.countDistinct("element_symbol")
            .alias("unique_gene_symbols"),

            F.countDistinct("class")
            .alias("unique_amr_classes")

        ).first().asDict()

        print("\nSTEP 3: DATASET STATISTICS")

        for key, value in metrics.items():
            print(f"{key}: {value:,}")

        # ----------------------------------------------------
        # STEP 4: MISSING VALUE ANALYSIS
        # ----------------------------------------------------

        available_columns = [
            c for c in METADATA_COLUMNS
            if c in df.columns
        ]

        missing_expressions = [

            F.sum(
                F.when(F.col(c).isNull(), 1)
                .otherwise(0)
            ).alias(c)

            for c in available_columns
        ]

        missing_stats = (
            df.agg(*missing_expressions)
            .first()
            .asDict()
        )

        print("\nSTEP 4: MISSING VALUE ANALYSIS")

        for column, count in missing_stats.items():

            percentage = (
                count / metrics["total_records"] * 100
            )

            print(
                f"{column}: {count:,} "
                f"({percentage:.2f}%)"
            )

        # ----------------------------------------------------
        # STEP 5: DUPLICATE ANALYSIS
        # ----------------------------------------------------

        duplicate_count = (
            metrics["total_records"]
            - df.dropDuplicates().count()
        )

        print(
            f"\nExact duplicate rows: {duplicate_count:,}"
        )

        # ----------------------------------------------------
        # STEP 6: TOP AMR GENES
        # ----------------------------------------------------

        print("\nTOP 15 DETECTED AMR GENES")

        (
            df.groupBy("element_symbol")
            .count()
            .orderBy(F.desc("count"))
            .show(15, truncate=False)
        )

        # ----------------------------------------------------
        # STEP 7: SPECIES DISTRIBUTION
        # ----------------------------------------------------

        print("\nTOP 15 BACTERIAL SPECIES")

        (
            df.groupBy("scientific_name")
            .count()
            .orderBy(F.desc("count"))
            .show(15, truncate=False)
        )

        # ----------------------------------------------------
        # STEP 8: SAVE PARQUET USING PYARROW
        # ----------------------------------------------------

        print("\nSTEP 8: SAVING PARQUET DATA")

        Path(OUTPUT_FILE).parent.mkdir(
            parents=True,
            exist_ok=True
        )

        # Convert the processed Spark DataFrame to Pandas.
        # Suitable for the current 135K-record dataset.
        cleaned_pdf = df.toPandas()

        saved_rows = len(cleaned_pdf)

        # Write compressed Parquet file
        cleaned_pdf.to_parquet(
            OUTPUT_FILE,
            engine="pyarrow",
            compression="snappy",
            index=False
        )

        del cleaned_pdf

        # ----------------------------------------------------
        # STEP 9: VALIDATE PARQUET OUTPUT
        # ----------------------------------------------------

        parquet_metadata = pq.read_metadata(OUTPUT_FILE)

        parquet_rows = parquet_metadata.num_rows

        parquet_size_mb = (
            Path(OUTPUT_FILE).stat().st_size
            / (1024 * 1024)
        )

        print("\nSTEP 9: PARQUET VALIDATION")

        print(f"Expected rows : {metrics['total_records']:,}")
        print(f"Saved rows    : {saved_rows:,}")
        print(f"Parquet rows  : {parquet_rows:,}")
        print(f"File size     : {parquet_size_mb:.2f} MB")

        if parquet_rows != metrics["total_records"]:
            raise RuntimeError(
                "Parquet row count does not match source!"
            )

        print("Parquet validation PASSED.")

        # ----------------------------------------------------
        # STEP 10: SAVE DATA QUALITY REPORT
        # ----------------------------------------------------

        Path(REPORT_FILE).parent.mkdir(
            parents=True,
            exist_ok=True
        )

        report = [

            "AMR-INSIGHT DATA QUALITY REPORT",
            "=" * 55,
            f"Input file: {INPUT_FILE}",
            f"Output file: {OUTPUT_FILE}",
            "",
            "DATASET STATISTICS",
            "-" * 40

        ]

        for key, value in metrics.items():

            report.append(
                f"{key}: {value:,}"
            )

        report.extend([

            "",
            f"Exact duplicate rows: {duplicate_count:,}",

            "",
            "MISSING VALUE ANALYSIS",
            "-" * 40

        ])

        for column, count in missing_stats.items():

            percentage = (
                count / metrics["total_records"] * 100
            )

            report.append(
                f"{column}: {count:,} ({percentage:.2f}%)"
            )

        report.extend([

            "",
            "PARQUET VALIDATION",
            "-" * 40,
            f"Saved records: {parquet_rows:,}",
            f"Parquet size: {parquet_size_mb:.2f} MB",
            "Validation: PASSED"

        ])

        Path(REPORT_FILE).write_text(
            "\n".join(report),
            encoding="utf-8"
        )

        print("\n" + "=" * 60)
        print("PROCESSING COMPLETED SUCCESSFULLY")
        print("=" * 60)

        print(f"Parquet: {OUTPUT_FILE}")
        print(f"Report : {REPORT_FILE}")

        df.unpersist()

    finally:

        spark.stop()


if __name__ == "__main__":
    main()
