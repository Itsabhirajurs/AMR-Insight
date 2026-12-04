from src.processing.spark_session import create_spark
from src.ingestion.load_dataset import discover_input, read_tabular
from src.preprocessing.clean_data import standardize_column_names, trim_string_columns

def main():
    spark = create_spark()
    try:
        path = discover_input()
        print(f"Reading: {path}")
        df = read_tabular(spark, str(path))
        print(f"Raw rows: {df.count()}")
        print("Original schema:")
        df.printSchema()
        cleaned = trim_string_columns(standardize_column_names(df))
        print("Standardized schema:")
        cleaned.printSchema()
        print("Next: map the confirmed source columns and write validated Parquet.")
    finally:
        spark.stop()

if __name__ == "__main__":
    main()
