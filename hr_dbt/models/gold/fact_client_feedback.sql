-- Grain = one row per client rating about one project

SELECT
    -- PK
    cf.feedback_id,

    d.date_key,
    p.project_sk,
    ps.client_id,

    cf.rating

FROM {{ ref('client_feedback_silver') }} AS cf


LEFT JOIN {{ ref('projects_silver') }} AS ps
    ON cf.project_id = ps.project_id

LEFT JOIN {{ ref('dim_date') }} AS d
    ON cf.feedback_date = d.full_date

LEFT JOIN {{ ref('dim_project') }} AS p
    ON  cf.project_id     = p.project_id
    AND cf.feedback_date >= p.valid_from
    AND cf.feedback_date <  p.valid_to