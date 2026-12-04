from pathlib import Path
from pyspark.sql import DataFrame

def write_parquet(df: DataFrame, output_path: str, mode: str = "overwrite") -> None:
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    df.write.mode(mode).parquet(output_path)
