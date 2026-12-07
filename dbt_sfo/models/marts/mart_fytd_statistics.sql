{# One row per FYTD report month, one column per metric. #}
{% set metrics_query %}
    SELECT DISTINCT METRICS
    FROM {{ ref('int_fytd_statistic') }}
    WHERE METRICS IS NOT NULL
    ORDER BY METRICS
{% endset %}

{% if execute %}
    {% set metrics = run_query(metrics_query).columns[0].values() %}
{% else %}
    {% set metrics = [] %}
{% endif %}

SELECT
    DATE_TRUNC('month', REPORT_DATE)       AS REPORT_MONTH,
    -- Assumes a July-June fiscal year (FY named for the year it ends in)
    YEAR(DATEADD('month', 6, REPORT_DATE)) AS FISCAL_YEAR,

    {%- for metric in metrics %}
    MAX(CASE WHEN METRICS = '{{ metric | replace("'", "''") }}' THEN CURRENT_VALUE END)
        AS {{ modules.re.sub('[^a-z0-9]+', '_', metric | lower).strip('_') }}_fytd
        {{- "," if not loop.last }}
    {%- endfor %}

FROM {{ ref('int_fytd_statistic') }}
GROUP BY
    DATE_TRUNC('month', REPORT_DATE),
    YEAR(DATEADD('month', 6, REPORT_DATE))
ORDER BY REPORT_MONTH