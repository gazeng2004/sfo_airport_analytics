{% macro clean_metric_name(column_name) %}
    CASE
        WHEN UPPER(TRIM({{ column_name }})) IN (
            'TOTAL AIRPORT PASSENGERS',
            'TOTAL AIRPORT PASSENGERS2'
        ) THEN 'Total Airport Passengers'
        WHEN UPPER(TRIM({{ column_name }})) = 'COMMUTERPASSENGER'
            THEN 'Commuter Passenger'
        WHEN UPPER(TRIM({{ column_name }})) = 'MAINLINEPASSENGER'
            THEN 'Mainline Passenger'
        ELSE INITCAP(
            REGEXP_REPLACE(
                REGEXP_REPLACE(TRIM({{ column_name }}), '[0-9]+$', ''),
                '[[:space:]]+', ' '
            )
        )
    END
{% endmacro %}