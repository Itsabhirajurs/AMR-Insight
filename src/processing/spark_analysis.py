"""Reusable Spark SQL aggregations; exact biological columns are mapped after schema audit."""
from pyspark.sql import DataFrame
from pyspark.sql import functions as F

def frequency_table(df: DataFrame, column: str, limit: int = 20) -> DataFrame:
    if column not in df.columns:
        raise ValueError(f"Column {column!r} not found. Available: {df.columns}")
    return (df.groupBy(F.col(column))
            .count()
            .orderBy(F.desc("count"))
            .limit(limit))
