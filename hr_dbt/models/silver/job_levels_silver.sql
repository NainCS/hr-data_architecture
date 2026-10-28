
-- Grain - one row per job level

WITH ranked as (
    SELECT 
        *,
        ROW_NUMBER() OVER(PARTITION BY level_id ORDER BY updated_at DESC) AS rn
    FROM {{ source('bronze', 'job_levels') }}
)

SELECT
    level_id,
    TRIM(title) AS level_title,
    CAST(level_rank AS INTEGER) AS level_rank,

    created_at,
    updated_at
FROM ranked
WHERE rn = 1