-- Use local MapReduce execution
SET hive.execution.engine=mr;
SET mapreduce.framework.name=local;
SET mapred.job.tracker=local;
SET hive.exec.mode.local.auto=true;

-- Enable dynamic partitions
SET hive.exec.dynamic.partition=true;
SET hive.exec.dynamic.partition.mode=nonstrict;
SET hive.exec.max.dynamic.partitions=1000;
SET hive.exec.max.dynamic.partitions.pernode=1000;

USE amr_insight;

-- Create external partitioned table
CREATE EXTERNAL TABLE IF NOT EXISTS amr_records_by_year (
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
    creation_date STRING
)
PARTITIONED BY (collection_year INT)
STORED AS PARQUET
LOCATION 'hdfs://namenode:8020/amr-insight/partitioned/amr_records_by_year';

-- Populate year partitions
INSERT OVERWRITE TABLE amr_records_by_year
PARTITION (collection_year)
SELECT
    target_data_id,
    scientific_name,
    protein_acc,
    biosample_acc,
    target_acc,
    contig_acc,
    element_symbol,
    element_name,
    type,
    scope,
    subtype,
    `class`,
    subclass,
    amr_method,
    pct_ref_coverage,
    pct_ref_identity,
    geo_loc_name,
    isolation_source,
    epi_type,
    host,
    strain,
    serovar,
    asm_acc,
    collection_date,
    bioproject_acc,
    amrfinderplus_version,
    creation_date,
    CAST(collection_year AS INT)
FROM amr_records;

-- Verify partitions
SHOW PARTITIONS amr_records_by_year;

-- Verify total records
SELECT COUNT(*) AS partitioned_records
FROM amr_records_by_year;