-- Configure local Hive execution
SET hive.execution.engine=mr;
SET mapreduce.framework.name=local;
SET mapred.job.tracker=local;
SET hive.exec.mode.local.auto=true;

USE amr_insight;

-- 1. Dataset summary
SELECT
    COUNT(*) AS total_records,
    COUNT(DISTINCT biosample_acc) AS unique_biosamples
FROM amr_records;

-- 2. Unique species, genes and AMR classes
SELECT COUNT(DISTINCT scientific_name) AS unique_species
FROM amr_records;

SELECT COUNT(DISTINCT element_symbol) AS unique_genes
FROM amr_records;

SELECT COUNT(DISTINCT `class`) AS unique_amr_classes
FROM amr_records;

-- 3. Top 15 resistance genes
SELECT
    element_symbol,
    COUNT(*) AS detection_records,
    COUNT(DISTINCT biosample_acc) AS unique_biosamples
FROM amr_records
GROUP BY element_symbol
ORDER BY detection_records DESC
LIMIT 15;

-- 4. Top 15 species
SELECT
    scientific_name,
    COUNT(*) AS detection_records,
    COUNT(DISTINCT biosample_acc) AS unique_biosamples
FROM amr_records
GROUP BY scientific_name
ORDER BY detection_records DESC
LIMIT 15;

-- 5. AMR class distribution
SELECT
    `class`,
    COUNT(*) AS detection_records,
    COUNT(DISTINCT biosample_acc) AS unique_biosamples
FROM amr_records
GROUP BY `class`
ORDER BY detection_records DESC;

-- 6. Top 15 reported locations
-- Exclude withheld-location placeholders
SELECT
    geo_loc_name,
    COUNT(*) AS detection_records,
    COUNT(DISTINCT biosample_acc) AS unique_biosamples
FROM amr_records
WHERE geo_loc_name IS NOT NULL
  AND TRIM(geo_loc_name) <> ''
  AND LOWER(geo_loc_name) NOT LIKE 'missing:%'
GROUP BY geo_loc_name
ORDER BY detection_records DESC
LIMIT 15;

-- 7. Collection year distribution
SELECT
    CAST(collection_year AS INT) AS collection_year,
    COUNT(*) AS detection_records,
    COUNT(DISTINCT biosample_acc) AS unique_biosamples
FROM amr_records
WHERE collection_year BETWEEN 2000 AND 2025
GROUP BY CAST(collection_year AS INT)
ORDER BY collection_year;