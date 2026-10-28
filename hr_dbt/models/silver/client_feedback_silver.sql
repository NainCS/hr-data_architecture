
-- Grain - one row per feedback
WITH ranked as(
    SELECT
        * ,
        ROW_NUMBER() OVER (PARTITION BY feedback_id ORDER BY updated_at DESC) as rn
    FROM {{ source('bronze', 'client_feedback') }}
)

SELECT
    feedback_id,
    project_id,

    CAST(rating AS INTEGER) AS rating,
    NULLIF(TRIM(comment), '') AS comment,
    CAST(feedback_date AS DATE) AS feedback_date,

    created_at,
    updated_at
    
FROM ranked
WHERE rn = 1