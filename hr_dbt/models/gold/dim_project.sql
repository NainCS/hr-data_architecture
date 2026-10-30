

--Grain = one row per project version - SCD2

WITH numbered AS (
    SELECT *,
    ROW_NUMBER() OVER (PARTITION BY project_id ORDER BY dbt_valid_from) AS version_number
    FROM {{ ref('projects_snapshots') }}
)

SELECT
    dbt_scd_id AS project_sk,     -- PK
    project_id,

    project_name,
    status,
    start_date,
    end_date,
    budget,
    
    CASE
        WHEN version_number = 1 THEN TIMESTAMP '1900-01-01 00:00:00'
        ELSE dbt_valid_from
    END AS valid_from,
    dbt_valid_to AS valid_to

FROM numbered