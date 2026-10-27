


--Grain is one row per employee

WITH ranked as(
    SELECT
        * ,
        ROW_NUMBER() OVER (PARTITION BY employee_id ORDER BY updated_at DESC) as rn
    FROM {{ source('bronze', 'employees') }}
)

SELECT
    employee_id,

    TRIM(first_name) AS first_name,
    TRIM(last_name) AS last_name,
    LOWER(TRIM(email)) AS email,
    
    country_id,
    department_id,
    level_id,
    
    hire_date,
    is_active,
    CAST(performance_review AS INTEGER) AS performance_review,

    created_at,
    updated_at

FROM ranked
WHERE rn = 1

