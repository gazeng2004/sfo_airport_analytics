WITH source AS (
    SELECT 
        "Metric_Raw"  AS METRIC_RAW,
        "Current"     AS "CURRENT",
        "Report_Date" AS REPORT_DATE,
        "Source_File" AS SOURCE_FILE
    FROM {{ source('sfo_raw', 'MONTHLY_STATISTICS') }}
),
cleaned AS (
    SELECT
        -- Standardize metric names
        {{ clean_metric_name('Metric_raw') }} AS METRICS,

        -- Keep only current values
        TRY_TO_NUMBER(
            REPLACE(TO_VARCHAR("CURRENT"), ',', '')
        ) AS CURRENT_VALUE,
        TO_DATE(REPORT_DATE) AS REPORT_DATE,
        YEAR(TO_DATE(REPORT_DATE)) AS REPORT_YEAR,
        MONTH(TO_DATE(REPORT_DATE)) AS REPORT_MONTH,
        TRIM(SOURCE_FILE) AS SOURCE_FILE
    FROM source
)
SELECT *
FROM cleaned
WHERE METRICS IS NOT NULL
  AND REPORT_DATE IS NOT NULL
