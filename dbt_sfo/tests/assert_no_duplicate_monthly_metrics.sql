SELECT
    METRICS,
    REPORT_DATE,
    COUNT(*) AS row_count
FROM {{ ref('int_monthly_statistics') }}
GROUP BY 1, 2
HAVING COUNT(*) > 1