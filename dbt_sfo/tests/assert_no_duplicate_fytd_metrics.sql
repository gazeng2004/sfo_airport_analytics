SELECT
    METRICS,
    DATE_TRUNC('month', REPORT_DATE) AS report_month,
    COUNT(*) AS row_count
FROM {{ ref('int_fytd_statistic') }}
GROUP BY 1, 2
HAVING COUNT(*) > 1