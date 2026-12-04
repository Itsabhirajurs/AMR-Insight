
import os
import sys
from pathlib import Path

# Force Spark workers to use the active BDSen interpreter.
os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

from pyspark.sql import SparkSession



# ============================================================
# CONFIGURATION
# ============================================================

PARQUET_FILE = "data/processed/amr_records.parquet"

REPORT_FILE = "reports/outputs/rdd_mapreduce_summary.txt"

TOP_N = 20


# ============================================================
# RDD MAPREDUCE FUNCTIONS
# ============================================================

def count_by_column(df, column):

    return (
        df.select(column)
        .rdd
        .map(lambda row: (row[0], 1))
        .filter(
            lambda pair:
            pair[0] is not None and str(pair[0]).strip() != ""
        )
        .reduceByKey(lambda a, b: a + b)
        .takeOrdered(
            TOP_N,
            key=lambda pair: (-pair[1], str(pair[0]))
        )
    )


def count_unique_biosamples_per_gene(df):

    # Map each record to (gene, biosample)
    gene_biosample_pairs = (
        df.select("element_symbol", "biosample_acc")
        .rdd
        .map(lambda row: (row[0], row[1]))
        .filter(
            lambda pair:
            pair[0] is not None and pair[1] is not None
        )
        .distinct()
    )

    # Count each unique biosample once per gene
    return (
        gene_biosample_pairs
        .map(lambda pair: (pair[0], 1))
        .reduceByKey(lambda a, b: a + b)
        .sortBy(lambda pair: (-pair[1], str(pair[0])))
        .take(TOP_N)
    )


# ============================================================
# MAIN
# ============================================================

def main():

    if not Path(PARQUET_FILE).exists():
        raise FileNotFoundError(
            f"Parquet dataset not found: {PARQUET_FILE}"
        )

    spark = (
        SparkSession.builder
        .appName("AMR-Insight-RDD-MapReduce")
        .master("local[2]")
        .config("spark.driver.memory", "4g")
        .config("spark.default.parallelism", "4")
        .getOrCreate()
    )

    spark.sparkContext.setLogLevel("WARN")

    try:

        print("\n" + "=" * 60)
        print("AMR-INSIGHT: RDD MAPREDUCE ANALYSIS")
        print("=" * 60)

        # 1. Read Parquet
        df = spark.read.parquet(PARQUET_FILE)

        required_columns = [
            "element_symbol",
            "scientific_name",
            "class",
            "biosample_acc"
        ]

        missing = [
            c for c in required_columns
            if c not in df.columns
        ]

        if missing:
            raise ValueError(
                f"Missing required columns: {missing}"
            )

        original_count = df.count()

        # Remove exact duplicate records for analysis
        analysis_df = df.dropDuplicates()

        unique_record_count = analysis_df.count()

        duplicates_removed = (
            original_count - unique_record_count
        )

        print("\nDATASET INFORMATION")
        print(f"Original records: {original_count:,}")
        print(f"Unique records: {unique_record_count:,}")
        print(f"Exact duplicates excluded: {duplicates_removed:,}")

        # 2. Gene frequency
        print("\n1. AMR GENE FREQUENCY")

        gene_counts = count_by_column(
            analysis_df,
            "element_symbol"
        )

        for gene, count in gene_counts:
            print(f"{gene:<25} {count:,}")

        # 3. Species distribution
        print("\n2. BACTERIAL SPECIES DISTRIBUTION")

        species_counts = count_by_column(
            analysis_df,
            "scientific_name"
        )

        for species, count in species_counts:
            print(f"{species:<65} {count:,}")

        # 4. Antimicrobial class distribution
        print("\n3. ANTIMICROBIAL CLASS DISTRIBUTION")

        class_counts = count_by_column(
            analysis_df,
            "class"
        )

        for amr_class, count in class_counts:
            print(f"{amr_class:<30} {count:,}")

        # 5. Unique biosamples containing each gene
        print("\n4. UNIQUE BIOSAMPLES PER GENE")

        biosample_gene_counts = (
            count_unique_biosamples_per_gene(analysis_df)
        )

        for gene, count in biosample_gene_counts:
            print(f"{gene:<25} {count:,}")

        # 6. Save report
        Path(REPORT_FILE).parent.mkdir(
            parents=True,
            exist_ok=True
        )

        report = [
            "AMR-INSIGHT RDD MAPREDUCE ANALYSIS",
            "=" * 55,
            f"Input: {PARQUET_FILE}",
            f"Original records: {original_count:,}",
            f"Unique records: {unique_record_count:,}",
            f"Exact duplicates excluded: {duplicates_removed:,}",
            "",
            "1. TOP AMR GENES",
            "-" * 40
        ]

        report.extend(
            f"{gene}: {count:,}"
            for gene, count in gene_counts
        )

        report.extend([
            "",
            "2. TOP BACTERIAL SPECIES",
            "-" * 40
        ])

        report.extend(
            f"{species}: {count:,}"
            for species, count in species_counts
        )

        report.extend([
            "",
            "3. ANTIMICROBIAL CLASS DISTRIBUTION",
            "-" * 40
        ])

        report.extend(
            f"{amr_class}: {count:,}"
            for amr_class, count in class_counts
        )

        report.extend([
            "",
            "4. UNIQUE BIOSAMPLES PER GENE",
            "-" * 40
        ])

        report.extend(
            f"{gene}: {count:,}"
            for gene, count in biosample_gene_counts
        )

        Path(REPORT_FILE).write_text(
            "\n".join(report),
            encoding="utf-8"
        )

        print("\n" + "=" * 60)
        print("RDD MAPREDUCE ANALYSIS COMPLETED")
        print("=" * 60)

        print(f"Report: {REPORT_FILE}")

    finally:
        spark.stop()


if __name__ == "__main__":
    main()
