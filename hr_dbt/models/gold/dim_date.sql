
-- Grain = One row per day - A calendar

WITH bounds AS (
    SELECT
        make_date(year(MIN(event_date)), 1, 1) AS start_date,
        make_date(year(MAX(event_date)), 12, 31) AS end_date
    FROM (
        SELECT work_date AS event_date FROM {{ ref('timesheets_silver') }}
        UNION ALL
        SELECT feedback_date FROM {{ ref('client_feedback_silver') }}
    )
),

date_spine AS (
    SELECT unnest(
        generate_series(start_date, end_date, INTERVAL 1 DAY)
    ) AS full_date
    FROM bounds
)

SELECT
    CAST(strftime(full_date, '%Y%m%d') AS INTEGER) AS date_key,
    CAST(full_date AS DATE)                         AS full_date,

    year(full_date)                                 AS year,
    quarter(full_date)                              AS quarter,
    month(full_date)                                AS month,
    monthname(full_date)                            AS month_name,
    day(full_date)                                  AS day_of_month,
    weekofyear(full_date)                           AS week_of_year,
    dayofweek(full_date)                            AS day_of_week,
    dayname(full_date)                              AS day_name   
FROM date_spine