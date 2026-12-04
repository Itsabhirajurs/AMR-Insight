# HDFS integration
HDFS is intentionally not enabled in the first setup milestone. We will add a Docker-based single-node HDFS service only after:
1. PySpark local smoke test passes.
2. The NCBI dataset schema and file size are confirmed.
3. The local Parquet pipeline is reproducible.

This avoids spending the two-day project window debugging infrastructure before producing biological results.
