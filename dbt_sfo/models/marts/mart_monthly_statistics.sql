{# One row per month, one column per metric. #}
{% set metrics_query %}
    SELECT DISTINCT METRICS
    FROM {{ ref('int_monthly_statistics') }}
    WHERE METRICS IS NOT NULL
    ORDER BY METRICS
{% endset %}

{% if execute %}
    {% set metrics = run_query(metrics_query).columns[0].values() %}
{% else %}
    {% set metrics = [] %}
{% endif %}

SELECT
    DATE_TRUNC('month', REPORT_DATE) AS REPORT_MONTH,
    YEAR(REPORT_DATE)                AS REPORT_YEAR,
    MONTH(REPORT_DATE)               AS REPORT_MONTH_NUM,

    {%- for metric in metrics %}
    MAX(CASE WHEN METRICS = '{{ metric | replace("'", "''") }}' THEN CURRENT_VALUE END)
        AS {{ modules.re.sub('[^a-z0-9]+', '_', metric | lower).strip('_') }}
        {{- "," if not loop.last }}
    {%- endfor %}

FROM {{ ref('int_monthly_statistics') }}
GROUP BY
    DATE_TRUNC('month', REPORT_DATE),
    YEAR(REPORT_DATE),
    MONTH(REPORT_DATE)
ORDER BY REPORT_MONTH