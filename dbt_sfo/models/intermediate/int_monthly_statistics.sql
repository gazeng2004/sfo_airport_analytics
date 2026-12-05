SELECT
    COALESCE(m.metrics, s.METRIC_RAW) AS METRICS,
    s.CURRENT_VALUE,
    s.REPORT_DATE,
    s.SOURCE_FILE

FROM {{ ref('stg_monthly_statistics') }} s

LEFT JOIN {{ ref('metric_mapping') }} m
    ON TRIM(s.METRIC_RAW) = m.metric_raw