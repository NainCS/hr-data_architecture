-- Grain = one row per timesheet (one employee, one project, one day)

SELECT
    -- PK
    ts.timesheet_id,

    -- foreign keys to the dimensions
    d.date_key,
    e.employee_sk,
    p.project_sk,
    ps.client_id,

    -- measures
    ts.hours,
    ts.is_chargeable

FROM {{ ref('timesheets_silver') }} AS ts


LEFT JOIN {{ ref('projects_silver') }} AS ps
    ON ts.project_id = ps.project_id


LEFT JOIN {{ ref('dim_date') }} AS d
    ON ts.work_date = d.full_date

LEFT JOIN {{ ref('dim_employee') }} AS e
    ON  ts.employee_id = e.employee_id
    AND ts.work_date  >= e.valid_from
    AND ts.work_date  <  e.valid_to

LEFT JOIN {{ ref('dim_project') }} AS p
    ON  ts.project_id = p.project_id
    AND ts.work_date >= p.valid_from
    AND ts.work_date <  p.valid_to