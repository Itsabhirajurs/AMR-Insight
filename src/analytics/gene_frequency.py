"""Gene frequency analysis placeholder; map the real gene column after data inspection."""
from src.processing.spark_analysis import frequency_table

def run(df, gene_column: str):
    return frequency_table(df, gene_column, limit=30)
