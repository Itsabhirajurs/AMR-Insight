"""Dataset discovery and initial read; schema-specific logic comes after download."""
from pathlib import Path
from pyspark.sql import DataFrame, SparkSession

SUPPORTED = {".csv", ".tsv"}

def discover_input(raw_dir: str = "data/raw") -> Path:
    candidates = [p for p in Path(raw_dir).iterdir()
                  if p.is_file() and p.suffix.lower() in SUPPORTED]
    if not candidates:
        raise FileNotFoundError(f"No CSV/TSV file found in {raw_dir}")
    if len(candidates) > 1:
        raise RuntimeError(
            f"Found multiple files: {[p.name for p in candidates]}. "
            "Keep the intended export clear or pass an explicit path."
        )
    return candidates[0]

def read_tabular(spark: SparkSession, path: str) -> DataFrame:
    suffix = Path(path).suffix.lower()
    sep = "\t" if suffix == ".tsv" else ","
    return (spark.read.option("header", True)
            .option("inferSchema", True)
            .option("sep", sep)
            .option("quote", '"')
            .option("escape", '"')
            .csv(path))
