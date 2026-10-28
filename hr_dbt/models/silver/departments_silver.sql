
-- Grain - One row per department

WITH ranked as(
    SELECT
        *,
        ROW_NUMBER() OVER(PARTITION BY department_id ORDER BY updated_at DESC) AS rn
    FROM {{ source('bronze', 'departments') }}
)

SELECT
    department_id,

    TRIM(name) AS department_name,

    created_at,
    updated_at
    
FROM ranked
WHERE rn = 1