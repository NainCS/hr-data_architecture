

-- Grain - One row per client

WITH ranked as(
    SELECT
        * ,
        ROW_NUMBER() OVER (PARTITION BY client_id ORDER BY updated_at DESC) as rn
    FROM {{ source('bronze', 'clients') }}
)

SELECT
    client_id,
    
    TRIM(name) AS client_name,
    TRIM(industry)  AS industry,
    country_id,
    is_active,
    created_at,
    updated_at
    
FROM ranked
WHERE rn = 1