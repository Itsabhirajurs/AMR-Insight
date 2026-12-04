"""Species frequency analysis placeholder."""
from src.processing.spark_analysis import frequency_table

def run(df, species_column: str):
    return frequency_table(df, species_column, limit=30)
