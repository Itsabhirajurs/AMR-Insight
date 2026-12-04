"""RDD MapReduce demonstration; adapt key field after inspecting the NCBI export."""
from pyspark.sql import DataFrame

def count_values_with_rdd(df: DataFrame, column: str, limit: int = 20):
    if column not in df.columns:
        raise ValueError(f"Column {column!r} not found. Available: {df.columns}")
    return (df.select(column).rdd
            .map(lambda row: (str(row[0]) if row[0] is not None else "UNKNOWN", 1))
            .reduceByKey(lambda a, b: a + b)
            .takeOrdered(limit, key=lambda x: -x[1]))
