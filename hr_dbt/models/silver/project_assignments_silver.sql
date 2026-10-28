
-- Grain - one row per project_assignment

WITH ranked as(
    SELECT
        * ,
        ROW_NUMBER() OVER (PARTITION BY assignment_id ORDER BY updated_at DESC) as rn
    FROM {{ source('bronze', 'project_assignments') }}
)

SELECT
    assignment_id,
    employee_id,
    project_id,

    TRIM(project_role) AS project_role,
    CAST(assigned_from AS DATE) AS assigned_from,
    CAST(assigned_to AS DATE) AS assigned_to,
    
    created_at,
    updated_at

FROM ranked
WHERE rn = 1