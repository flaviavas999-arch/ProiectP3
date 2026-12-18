
-- ============================================================
-- CRITICAL INFRASTRUCTURE WITHIN RADIUS
-- ============================================================

WITH incident AS (
    SELECT ST_Transform(
        ST_SetSRID(
            ST_MakePoint(21.2257, 45.7489),
            4326
        ),
        32634
    ) AS geom
)

SELECT
    ci.id,
    ci.name,
    ci.category,
    ci.subcategory,
    ci.city,
    ROUND(
        ST_Distance(ci.geom, incident.geom)::NUMERIC,
        2
    ) AS distance_m

FROM critical_infrastructure ci
CROSS JOIN incident

WHERE ST_DWithin(
    ci.geom,
    incident.geom,
    2000
)

ORDER BY ci.geom <-> incident.geom;
