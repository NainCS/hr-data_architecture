

-- Grain - one row per project
WITH ranked as(
    SELECT
        * ,
        ROW_NUMBER() OVER (PARTITION BY project_id ORDER BY updated_at DESC) as rn
    FROM {{ source('bronze', 'projects') }}
)

SELECT
    project_id,
    client_id,
    TRIM(name) AS project_name,
    LOWER(TRIM(status)) AS status,
    CAST(start_date AS DATE) AS start_date,
    CAST(end_date AS DATE) AS end_date,
    CAST(budget AS DECIMAL(12, 2)) AS budget,

    created_at,
    updated_at
    
FROM ranked
WHERE rn = 1