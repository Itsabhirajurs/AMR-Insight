# AMR-Insight development instructions

- Work inside the `BDSen` Python virtual environment.
- Keep reusable Python code under `src/`; keep Streamlit presentation code under `dashboard/`.
- Never invent source columns. Inspect the downloaded NCBI export and document its exact schema before mapping fields.
- Preserve the original download unchanged under `data/raw/`.
- Do not commit raw datasets, credentials, `.env`, or generated large outputs.
- Distinguish AMR gene detection from phenotypic antimicrobial susceptibility. Do not claim a detected gene proves clinical resistance.
- Track total rows, distinct isolate IDs, distinct gene identifiers, null counts, and duplicate semantics separately.
- Prefer reproducible scripts over one-off notebook-only logic.
- Keep Spark local mode memory-conscious; start with `local[*]`, 4 GB driver memory, and a small shuffle partition count.
- Add tests for transformations and aggregation logic.
- Before adding Docker/HDFS/Hive services, ensure the local Spark pipeline runs successfully.
- Explain commands for Windows PowerShell and avoid Bash-only syntax.
