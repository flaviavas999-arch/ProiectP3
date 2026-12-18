
-- ============================================================
-- CRITICAL INFRASTRUCTURE BY ADMINISTRATIVE UNIT
-- ============================================================

SELECT
    au.name AS locality,
    ci.category,
    COUNT(ci.id) AS infrastructure_count

FROM administrative_units au

LEFT JOIN critical_infrastructure ci
    ON ST_Within(
        ST_PointOnSurface(ci.geom),
        au.geom
    )

GROUP BY
    au.id,
    au.name,
    ci.category

ORDER BY
    au.name,
    ci.category;
