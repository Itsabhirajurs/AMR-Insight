"""Spark session factory for AMR-Insight."""
from pyspark.sql import SparkSession

def create_spark(app_name: str = "AMR-Insight", master: str = "local[*]") -> SparkSession:
    return (
        SparkSession.builder
        .appName(app_name)
        .master(master)
        .config("spark.driver.memory", "4g")
        .config("spark.sql.shuffle.partitions", "8")
        .config("spark.sql.adaptive.enabled", "true")
        .getOrCreate()
    )
