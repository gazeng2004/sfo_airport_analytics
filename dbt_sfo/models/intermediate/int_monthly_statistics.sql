SELECT
    COALESCE(m.metrics, s.METRICS) AS METRICS,
    s.CURRENT_VALUE,
    s.REPORT_DATE,
    s.SOURCE_FILE

FROM {{ ref('stg_monthly_statistics') }} s

LEFT JOIN {{ ref('metric_mapping') }} m
    ON s.METRICS = m.metric_raw