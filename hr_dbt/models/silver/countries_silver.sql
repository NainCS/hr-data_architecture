
-- Grain one row per country

WITH ranked as (
    SELECT
        *,
        ROW_NUMBER() OVER (PARTITION BY country_id ORDER BY updated_at DESC) as rn
    FROM {{ source('bronze', 'countries') }}
)

SELECT
    country_id,

    TRIM(name) AS country_name,
    UPPER(TRIM(currency)) AS currency,
    TRIM(region) AS region,

    created_at,
    updated_at
    
FROM ranked
WHERE rn = 1