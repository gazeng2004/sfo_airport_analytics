WITH source AS (
    SELECT *
    FROM {{ source('sfo_raw', 'MONTHLY_STATISTICS') }}
),
cleaned AS (
    SELECT
        -- Standardize metric names
        CASE
            WHEN UPPER(TRIM(METRIC_RAW)) IN (
                'TOTAL AIRPORT PASSENGERS',
                'TOTAL AIRPORT PASSENGERS2'
            ) THEN 'Total Airport Passengers'

            WHEN UPPER(TRIM(METRIC_RAW)) = 'COMMUTERPASSENGER'
                THEN 'Commuter Passenger'

            WHEN UPPER(TRIM(METRIC_RAW)) = 'MAINLINEPASSENGER'
                THEN 'Mainline Passenger'

            ELSE INITCAP(
                REGEXP_REPLACE(
                    REGEXP_REPLACE(
                        TRIM(METRIC_RAW),
                        '[0-9]+$',
                        ''
                    ),
                    '[[:space:]]+',
                    ' '
                )
            )
        END AS METRICS,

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
