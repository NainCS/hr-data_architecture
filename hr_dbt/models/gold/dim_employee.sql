

-- Grain = One row per employee version - SCD2 via snapshots
WITH numbered AS (
    SELECT *,
        ROW_NUMBER() OVER (PARTITION BY employee_id ORDER BY dbt_valid_from) AS version_number
    FROM {{ ref('employees_snapshots') }}
)

-- Flattening the dimensions 
SELECT
    -- keys
    es.dbt_scd_id AS employee_sk,       --PK
    es.employee_id,

    -- the employee
    es.first_name,
    es.last_name,
    es.email,
    es.hire_date,
    es.is_active,
    es.performance_review,

    -- names flattened from the other dimensions
    ds.department_name, 
    jls.level_title, 
    jls.level_rank, 
    cs.country_name, 
    cs.region,

    -- SCD2 columns from the snapshots
    CASE
        WHEN es.version_number = 1 THEN TIMESTAMP '1900-01-01 00:00:00'
        ELSE es.dbt_valid_from
    END AS valid_from,
    es.dbt_valid_to AS valid_to  

FROM numbered AS es
LEFT JOIN {{ ref('departments_silver') }} AS ds
ON es.department_id = ds.department_id
LEFT JOIN {{ ref('job_levels_silver') }} AS jls
ON es.level_id = jls.level_id
LEFT JOIN {{ ref('countries_silver') }} AS cs
ON es.country_id = cs.country_id