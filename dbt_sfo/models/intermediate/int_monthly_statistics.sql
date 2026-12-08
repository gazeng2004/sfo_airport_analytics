SELECT
    s.METRIC_RAW,
    COALESCE(m.metrics, s.METRIC_RAW) AS METRICS,
    s.CURRENT_VALUE,
    s.REPORT_DATE,
    s.REPORT_YEAR,
    s.REPORT_MONTH,
    s.SOURCE_FILE,

    CASE
        WHEN m.metrics IS NOT NULL THEN TRUE
        ELSE FALSE
    END AS IS_MAPPED

FROM {{ ref('stg_monthly_statistics') }} s

LEFT JOIN {{ ref('metric_mapping') }} m
    ON TRIM(s.METRIC_RAW) = TRIM(m.metric_raw)