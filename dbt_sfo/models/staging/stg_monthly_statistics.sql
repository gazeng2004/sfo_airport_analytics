WITH source AS (
    SELECT
        "Metric_Raw"  AS METRIC_RAW,
        "Parent"      AS PARENT,
        "Current"     AS "CURRENT",
        "Report_Date" AS REPORT_DATE,
        "Source_File" AS SOURCE_FILE
    FROM {{ source('sfo_raw', 'MONTHLY_STATISTICS') }}
),

cleaned AS (
    SELECT
        CASE
            WHEN NULLIF(TRIM(PARENT), '') IS NOT NULL
                THEN TRIM(PARENT) || ' - ' || TRIM(METRIC_RAW)
            ELSE TRIM(METRIC_RAW)
        END AS METRIC_RAW,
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
WHERE METRIC_RAW IS NOT NULL
  AND REPORT_DATE IS NOT NULL