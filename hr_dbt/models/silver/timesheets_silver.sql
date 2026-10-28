
-- Grain - One row per timesheet

WITH ranked as(
    SELECT
        * ,
        ROW_NUMBER() OVER (PARTITION BY timesheet_id ORDER BY updated_at DESC) as rn
    FROM {{ source('bronze', 'timesheets') }}
)

SELECT
    timesheet_id,
    employee_id,
    project_id,

    CAST(work_date AS DATE) AS work_date,
    CAST(hours AS DECIMAL(4, 2)) AS hours,

    is_chargeable,
    created_at,
    updated_at
    
FROM ranked
WHERE rn = 1