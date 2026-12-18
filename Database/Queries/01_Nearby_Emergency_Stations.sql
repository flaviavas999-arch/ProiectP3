
-- ============================================================
-- NEARBY EMERGENCY STATIONS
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
    es.id,
    es.name,
    es.category,
    es.city,
    es.total_crews,
    es.available_crews,
    ROUND(
        ST_Distance(es.geom, incident.geom)::NUMERIC,
        2
    ) AS distance_m

FROM emergency_stations es
CROSS JOIN incident

WHERE ST_DWithin(
    es.geom,
    incident.geom,
    10000
)

ORDER BY es.geom <-> incident.geom
LIMIT 10;
