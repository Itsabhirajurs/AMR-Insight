"""Isolate-level gene co-occurrence will be implemented after schema validation."""
def run(df, isolate_column: str, gene_column: str):
    required = {isolate_column, gene_column}
    missing = required.difference(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    # Pair generation is intentionally deferred until duplicate/row semantics
    # and isolate identifiers are verified from the downloaded export.
    raise NotImplementedError("Implement after confirming isolate and gene field semantics.")
