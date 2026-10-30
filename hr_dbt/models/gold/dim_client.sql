

-- Grain = one row per client - SCD1


SELECT
    cl.client_id AS client_id,
    cl.client_name AS client_name,
    cl.industry AS industry,
    cl.is_active AS is_active,
    co.country_name AS country_name,
    co.region AS region
    
FROM {{ ref('clients_silver') }} AS cl
LEFT JOIN {{ ref('countries_silver') }} AS co
ON cl.country_id = co.country_id