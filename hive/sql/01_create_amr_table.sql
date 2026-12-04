CREATE DATABASE IF NOT EXISTS amr_insight;

USE amr_insight;

CREATE EXTERNAL TABLE IF NOT EXISTS amr_records (
    target_data_id STRING,
    scientific_name STRING,
    protein_acc STRING,
    biosample_acc STRING,
    target_acc STRING,
    contig_acc STRING,
    element_symbol STRING,
    element_name STRING,
    type STRING,
    scope STRING,
    subtype STRING,
    `class` STRING,
    subclass STRING,
    amr_method STRING,
    pct_ref_coverage DOUBLE,
    pct_ref_identity DOUBLE,
    geo_loc_name STRING,
    isolation_source STRING,
    epi_type STRING,
    host STRING,
    strain STRING,
    serovar STRING,
    asm_acc STRING,
    collection_date STRING,
    bioproject_acc STRING,
    amrfinderplus_version STRING,
    creation_date STRING,
    collection_year DOUBLE
)
STORED AS PARQUET
LOCATION 'hdfs://namenode:8020/amr-insight/processed';

-- Verify the table
DESCRIBE amr_records;

-- Count records
SELECT COUNT(*) AS total_records
FROM amr_records;