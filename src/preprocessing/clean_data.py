"""Generic first-pass cleaning. Biological field mapping follows schema inspection."""
from pyspark.sql import DataFrame
from pyspark.sql import functions as F

def standardize_column_names(df: DataFrame) -> DataFrame:
    result = df
    for old in df.columns:
        new = (old.strip().lower().replace(" ", "_").replace("-", "_")
               .replace("/", "_").replace("%", "pct").replace("(", "")
               .replace(")", "").replace(".", "_"))
        if old != new:
            result = result.withColumnRenamed(old, new)
    return result

def trim_string_columns(df: DataFrame) -> DataFrame:
    for name, dtype in df.dtypes:
        if dtype == "string":
            df = df.withColumn(name, F.trim(F.col(name)))
    return df
